from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import glob
import re
import logging
from typing import Dict, Any, Tuple

logging.basicConfig(level=logging.INFO, format='%(message)s')

def parse_strings(filepath: str) -> Dict[str, str]:
    parsed = {}
    if not os.path.exists(filepath): return parsed
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.match(r'^"([^"]+)"\s*=\s*"(.*)";', line)
            if match:
                parsed[match.group(1)] = match.group(2).replace('\\n', '\n')
    return parsed

def add_corners(im: Image.Image, rad: int) -> Image.Image:
    if rad <= 0: return im
    circle = Image.new('L', (rad * 2, rad * 2), 0)
    draw = ImageDraw.Draw(circle)
    draw.ellipse((0, 0, rad * 2 - 1, rad * 2 - 1), fill=255)
    alpha = Image.new('L', im.size, 255)
    w, h = im.size
    alpha.paste(circle.crop((0, 0, rad, rad)), (0, 0))
    alpha.paste(circle.crop((0, rad, rad, rad * 2)), (0, h - rad))
    alpha.paste(circle.crop((rad, 0, rad * 2, rad)), (w - rad, 0))
    alpha.paste(circle.crop((rad, rad, rad * 2, rad * 2)), (w - rad, h - rad))
    im.putalpha(alpha)
    return im

def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 6:
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return (255, 255, 255)

def get_fitted_font(text: str, max_width: int, start_size: int, font_path: str):
    size = start_size
    while size > 20:
        try:
            font = ImageFont.truetype(font_path, size)
        except OSError:
            logging.warning(f"Could not load font at {font_path}. Falling back to default font.")
            return ImageFont.load_default()
        
        try:
            w, h = font.getsize(text)
        except AttributeError:
            bbox = font.getbbox(text)
            w = bbox[2] - bbox[0]
            
        if w < max_width:
            return font
        size -= 4
    try:
        return ImageFont.truetype(font_path, size)
    except OSError:
        logging.warning(f"Could not load font at {font_path}. Falling back to default font.")
        return ImageFont.load_default()

def compose_image(img_path: str, output_path: str, title: str, keyword: str, config: Dict[str, Any], device_type: str):
    print(f"Processing {os.path.basename(img_path)} ({device_type})...")
    is_tablet = device_type in ("tablet_7", "tablet_10")
    
    bg_width = 2732 if is_tablet else 1600
    bg_height = 2048 if is_tablet else 3200
    
    bg = Image.open(config.get("background")).convert("RGBA")
    try:
        resample = Image.Resampling.LANCZOS
    except AttributeError:
        resample = Image.LANCZOS
        
    bg = bg.resize((bg_width, bg_height), resample)
    
    screenshot = Image.open(img_path).convert("RGBA")
    
    scale_factor = config.get("screenshot_scale", 0.70)
    target_height = int(bg_height * scale_factor)
    aspect_ratio = screenshot.width / screenshot.height
    target_width = int(target_height * aspect_ratio)
    screenshot = screenshot.resize((target_width, target_height), resample)
    
    if device_type == "tablet_10":
        rad = config.get("device_radius_tablet", 60)
    elif device_type == "tablet_7":
        rad = config.get("device_radius_seven_inch", 70)
    else:
        rad = config.get("device_radius_phone", 80)
        
    screenshot = add_corners(screenshot, rad=rad)
    
    shadow = Image.new('RGBA', bg.size, (0,0,0,0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_x = (bg_width - target_width) // 2
    shadow_y = (bg_height - target_height) // 2 + (40 if is_tablet else 120)
    
    shadow_opacity = config.get("shadow_opacity", 150)
    shadow_draw.rectangle(
        [shadow_x, shadow_y, shadow_x + target_width, shadow_y + target_height], 
        fill=(0, 0, 0, shadow_opacity)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(config.get("shadow_radius", 50)))
    bg = Image.alpha_composite(bg, shadow)
    
    bg.paste(screenshot, (shadow_x, shadow_y), screenshot)
    
    draw = ImageDraw.Draw(bg)
    
    max_title_width = bg_width - 160
    title_font_path = config.get("title_font")
    title_font = get_fitted_font(title, max_title_width, 160 if is_tablet else 180, title_font_path)
    
    try:
        title_w, _ = title_font.getsize(title)
    except AttributeError:
        bbox = draw.textbbox((0, 0), title, font=title_font)
        title_w = bbox[2] - bbox[0]
        
    title_x = (bg_width - title_w) // 2
    title_y = 120 if is_tablet else 250
    title_color = hex_to_rgb(config.get("title_color", "#ffffff"))
    draw.text((title_x, title_y), title, fill=title_color, font=title_font)
    
    kw_y = shadow_y + target_height + (60 if is_tablet else 140)
    lines = keyword.split('\n')
    kw_font_path = config.get("keyword_font")
    kw_font = get_fitted_font(lines[0] if lines else "", bg_width - 100, 45 if is_tablet else 55, kw_font_path)
    kw_color = hex_to_rgb(config.get("keyword_color", "#c8c8c8"))
    
    for line in lines:
        try:
            kw_w, kw_h = kw_font.getsize(line)
        except AttributeError:
            bbox = draw.textbbox((0, 0), line, font=kw_font)
            kw_w = bbox[2] - bbox[0]
            kw_h = bbox[3] - bbox[1]
            
        kw_x = (bg_width - kw_w) // 2
        draw.text((kw_x, kw_y), line, fill=kw_color, font=kw_font)
        kw_y += kw_h + 20
        
    bg = bg.convert("RGB")
    bg.save(output_path, quality=95)

def get_device_type(folder_name: str, filename: str) -> str:
    combined_name = (folder_name + filename).lower()
    if "teninch" in combined_name or "ipad pro" in combined_name or "12.9" in combined_name or "10" in combined_name:
        return "tablet_10"
    elif "seveninch" in combined_name or "ipad" in combined_name or "9.7" in combined_name or "7" in combined_name:
        return "tablet_7"
    elif "tablet" in combined_name:
        return "tablet_10"
    return "phone"

def compose_marketing_assets(config: Dict[str, Any]):
    base_dir = config.get("base_dir")
    if not os.path.exists(base_dir):
        logging.error(f"Base directory does not exist: {base_dir}")
        return

    title_strings = parse_strings(os.path.join(base_dir, "title.strings"))
    keyword_strings = parse_strings(os.path.join(base_dir, "keyword.strings"))
    
    default_title = config.get("fallback_title", "Upnext")
    default_keyword = config.get("default_disclaimer", "")
    exclude_files = config.get("exclude_files", [])
    
    folders_to_scan = ['phoneScreenshots', 'sevenInchScreenshots', 'tenInchScreenshots', '.']
    
    processed_files = set()
    
    for folder in folders_to_scan:
        dir_path = os.path.join(base_dir, "images", folder)
        if folder == '.':
            dir_path = base_dir # Support flat directory structure (iOS fastlane default)

        if not os.path.exists(dir_path): continue
        if not os.path.isdir(dir_path): continue
        
        for img_path in glob.glob(os.path.join(dir_path, "*.png")):
            if img_path in processed_files: continue
            
            filename = os.path.basename(img_path)
            
            if "_framed" in filename or "_trimmed" in filename: continue
            if "background" in filename: continue
            
            excluded = False
            for exclude in exclude_files:
                if exclude in filename:
                    excluded = True
                    break
            if excluded: continue
            
            name_no_ext = os.path.splitext(filename)[0]
            
            # Map title based on partial match
            key = next((k for k in title_strings.keys() if k in name_no_ext), None)
            title = title_strings.get(key, default_title)
            keyword = keyword_strings.get(key, default_keyword)
            
            device_type = get_device_type(folder, filename)
            
            output_path = os.path.join(dir_path, f"{name_no_ext}_framed.png")
            try:
                compose_image(img_path, output_path, title, keyword, config, device_type)
                processed_files.add(img_path)
            except Exception as e:
                logging.error(f"Failed to process {filename}: {e}")

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import glob
import re

def parse_strings(filepath):
    parsed = {}
    if not os.path.exists(filepath): return parsed
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.match(r'^"([^"]+)"\s*=\s*"(.*)";', line)
            if match:
                parsed[match.group(1)] = match.group(2).replace('\\n', '\n')
    return parsed

def add_corners(im, rad):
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

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 6:
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return (255, 255, 255)

def get_fitted_font(text, max_width, start_size, font_path):
    size = start_size
    while size > 20:
        try:
            font = ImageFont.truetype(font_path, size)
        except Exception:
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
    except:
        return ImageFont.load_default()

def compose_image(img_path, output_path, title, keyword, config, is_tablet):
    print(f"Processing {os.path.basename(img_path)}...")
    bg_width = 2732 if is_tablet else 1600
    bg_height = 2048 if is_tablet else 3200
    
    bg = Image.open(config.get("background")).convert("RGBA")
    try:
        resample = Image.Resampling.LANCZOS
    except AttributeError:
        resample = Image.LANCZOS
        
    bg = bg.resize((bg_width, bg_height), resample)
    
    screenshot = Image.open(img_path).convert("RGBA")
    
    target_height = int(bg_height * 0.70)
    aspect_ratio = screenshot.width / screenshot.height
    target_width = int(target_height * aspect_ratio)
    screenshot = screenshot.resize((target_width, target_height), resample)
    
    rad = config.get("device_radius_tablet") if is_tablet else config.get("device_radius_phone")
    screenshot = add_corners(screenshot, rad=rad)
    
    shadow = Image.new('RGBA', bg.size, (0,0,0,0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_x = (bg_width - target_width) // 2
    shadow_y = (bg_height - target_height) // 2 + (40 if is_tablet else 120)
    
    shadow_opacity = config.get("shadow_opacity")
    shadow_draw.rectangle(
        [shadow_x, shadow_y, shadow_x + target_width, shadow_y + target_height], 
        fill=(0, 0, 0, shadow_opacity)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(config.get("shadow_radius")))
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
    title_color = hex_to_rgb(config.get("title_color"))
    draw.text((title_x, title_y), title, fill=title_color, font=title_font)
    
    kw_y = shadow_y + target_height + (60 if is_tablet else 140)
    lines = keyword.split('\n')
    kw_font_path = config.get("keyword_font")
    kw_font = get_fitted_font(lines[0] if lines else "", bg_width - 100, 45 if is_tablet else 55, kw_font_path)
    kw_color = hex_to_rgb(config.get("keyword_color"))
    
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

def compose_marketing_assets(config):
    base_dir = config.get("base_dir")
    title_strings = parse_strings(os.path.join(base_dir, "title.strings"))
    keyword_strings = parse_strings(os.path.join(base_dir, "keyword.strings"))
    
    default_title = config.get("fallback_title", "Upnext")
    default_keyword = config.get("default_disclaimer", "")
    
    for folder in ['phoneScreenshots', 'tenInchScreenshots']:
        is_tablet = (folder == 'tenInchScreenshots')
        dir_path = os.path.join(base_dir, "images", folder)
        if not os.path.exists(dir_path): continue
        
        for img_path in glob.glob(os.path.join(dir_path, "*.png")):
            if "_framed" in img_path or "_trimmed" in img_path: continue
            if "background" in img_path: continue
            if "01_dashboard.png" in os.path.basename(img_path): continue
            
            filename = os.path.basename(img_path)
            name_no_ext = os.path.splitext(filename)[0]
            
            # Map title based on partial match
            key = next((k for k in title_strings.keys() if k in name_no_ext), None)
            title = title_strings.get(key, default_title)
            keyword = keyword_strings.get(key, default_keyword)
            
            output_path = os.path.join(dir_path, f"{name_no_ext}_framed.png")
            compose_image(img_path, output_path, title, keyword, config, is_tablet)

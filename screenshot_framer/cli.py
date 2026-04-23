import argparse
import json
import sys
from .core import compose_marketing_assets

def get_default_config():
    return {
        "base_dir": "./fastlane/metadata/android/en-US",
        "background": "./fastlane/metadata/android/en-US/background.png",
        "title_font": "/System/Library/Fonts/SFCompact.ttf",
        "keyword_font": "/System/Library/Fonts/SFCompact.ttf",
        "title_color": "#ffffff",
        "keyword_color": "#c8c8c8",
        "device_radius_phone": 80,
        "device_radius_seven_inch": 70,
        "device_radius_tablet": 60,
        "shadow_radius": 50,
        "shadow_opacity": 150,
        "fallback_title": "Upnext",
        "default_disclaimer": "",
        "screenshot_scale": 0.70,
        "exclude_files": ["01_dashboard.png"]
    }

def main():
    parser = argparse.ArgumentParser(description="A robust, Pillow-based alternative to fastlane frameit.")
    parser.add_argument("--config", "-c", type=str, help="Path to a JSON configuration file.")
    args = parser.parse_args()
    
    config = get_default_config()
    
    if args.config:
        try:
            with open(args.config, 'r') as f:
                user_config = json.load(f)
                config.update(user_config)
            print(f"Loaded configuration from {args.config}")
        except Exception as e:
            print(f"Error loading config file: {e}")
            sys.exit(1)
    else:
        print("No config file provided. Running with default configurations.")
        
    try:
        compose_marketing_assets(config)
        print("Marketing assets successfully composited!")
    except Exception as e:
        print(f"Failed to compose marketing assets: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

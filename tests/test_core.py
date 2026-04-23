import unittest
import os
import tempfile
from screenshot_framer.core import hex_to_rgb, get_device_type, parse_strings, add_corners
from PIL import Image

class TestCore(unittest.TestCase):

    def test_hex_to_rgb(self):
        self.assertEqual(hex_to_rgb("#ffffff"), (255, 255, 255))
        self.assertEqual(hex_to_rgb("ffffff"), (255, 255, 255))
        self.assertEqual(hex_to_rgb("#000000"), (0, 0, 0))
        self.assertEqual(hex_to_rgb("#ff0000"), (255, 0, 0))
        # Test fallback
        self.assertEqual(hex_to_rgb("invalid"), (255, 255, 255))

    def test_get_device_type(self):
        # Phone logic
        self.assertEqual(get_device_type("phoneScreenshots", "01_login.png"), "phone")
        
        # 10 inch logic
        self.assertEqual(get_device_type("tenInchScreenshots", "01_login.png"), "tablet_10")
        self.assertEqual(get_device_type(".", "iPad Pro-12.9-01_login.png"), "tablet_10")
        self.assertEqual(get_device_type(".", "my_app_tablet_10.png"), "tablet_10")
        
        # 7 inch logic
        self.assertEqual(get_device_type("sevenInchScreenshots", "01_login.png"), "tablet_7")
        self.assertEqual(get_device_type(".", "iPad-9.7-01_login.png"), "tablet_7")
        self.assertEqual(get_device_type(".", "my_app_7.png"), "tablet_7")

    def test_parse_strings(self):
        # Create a temporary strings file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.strings') as tmp:
            tmp.write('"test_key" = "Hello World";\n')
            tmp.write('"another_key" = "Line 1\\nLine 2";\n')
            tmp_path = tmp.name

        try:
            parsed = parse_strings(tmp_path)
            self.assertEqual(parsed.get("test_key"), "Hello World")
            self.assertEqual(parsed.get("another_key"), "Line 1\nLine 2")
        finally:
            os.remove(tmp_path)

    def test_add_corners(self):
        # Create a solid black image
        img = Image.new('RGB', (100, 100), color=(0, 0, 0))
        
        # Add corners
        rounded = add_corners(img, 10)
        
        # Check that it has an alpha channel now
        self.assertEqual(rounded.mode, 'RGBA')
        
        # The top-left corner (0,0) should be transparent (alpha=0) because of the 10px radius
        self.assertEqual(rounded.getpixel((0, 0))[3], 0)
        
        # The center (50,50) should still be opaque (alpha=255)
        self.assertEqual(rounded.getpixel((50, 50))[3], 255)

if __name__ == '__main__':
    unittest.main()

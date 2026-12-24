import tempfile
import unittest
from pathlib import Path

try:
    import PIL  # noqa: F401
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False


@unittest.skipUnless(HAS_PILLOW, "Pillow not installed")
class OverlayTest(unittest.TestCase):
    def test_guide_and_overlay_are_written(self):
        from PIL import Image

        from yidaohu import ArcSpec
        from yidaohu.overlay import draw_overlay, make_guide

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            guide = make_guide(tmp / "guide.png", ArcSpec(640, 360))
            with Image.open(guide) as image:
                self.assertEqual(image.size, (640, 360))
                self.assertEqual(image.mode, "RGBA")

            still = tmp / "still.png"
            Image.new("RGB", (640, 360), (30, 60, 90)).save(still)
            checked = draw_overlay(still, tmp / "checked.png")
            with Image.open(checked) as image:
                self.assertEqual(image.size, (640, 360))


if __name__ == "__main__":
    unittest.main()

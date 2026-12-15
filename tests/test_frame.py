"""Chart ramkasi (bot/frame.py): sarlavha tasmasi, panel va homiylar qatori."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from bot import ads, charts, config, frame


class FrameTest(unittest.TestCase):
    def body(self) -> Image.Image:
        return Image.new("RGBA", (1140, 900), (0, 0, 0, 0))

    def test_frame_adds_header_title_and_ad_strip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = frame.compose(self.body(), Path(tmp) / "x.png", "Sarlavha", "Birinchi qator\nIkkinchi qator", "POYGA")
            with Image.open(out) as opened:
                img = opened.convert("RGB")
            self.assertEqual(img.width, 1140)
            self.assertGreater(img.height, 900 + round(1140 * frame.HEADER))      # tasma + sarlavha + reklama
            r, g, b = img.getpixel((570, 20))
            self.assertGreater(b, r)                                              # tepada binafsha tasma
            with patch.object(ads, "ENABLED", False):
                plain = frame.compose(self.body(), Path(tmp) / "y.png", "Sarlavha")
            with Image.open(plain) as small:
                self.assertLess(small.height, img.height)                         # reklamasiz va izohsiz pastroq

    def test_very_long_title_still_fits(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = frame.compose(self.body(), Path(tmp) / "x.png", "Juda " * 30 + "uzun sarlavha")
            with Image.open(out) as img:
                self.assertEqual(img.width, 1140)

    def test_fonts_are_bundled(self):
        """Shrift bo'lmasa rasm standart shriftda chiqadi — repoda turishi shart."""
        for name in ("Unbounded.ttf", "BarlowCondensed-Medium.ttf", "BarlowCondensed-SemiBold.ttf",
                     "BarlowCondensed-Bold.ttf", "BarlowCondensed-ExtraBold.ttf"):
            self.assertTrue((config.ROOT / "assets" / "fonts" / name).is_file(), name)

    def test_charts_go_through_the_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = charts.race_chart(Path(tmp) / "race.png", title="Poyga", subtitle="GW1—GW3", gws=[1, 2, 3],
                                    runners=[charts.Runner("A", [1, 2, 1], ("10", "5", "—", "—", "—", "—")),
                                             charts.Runner("B", [2, 1, 2], ("9", "4", "—", "-1", "—", "—"))])
            with Image.open(out) as img:               # Windowsda ochiq fayl papkani o'chirishga to'sqinlik qiladi
                self.assertEqual(img.width, round(charts.RACE_FIG[0] * 150))
            self.assertGreater(Path(out).stat().st_size, 10_000)


if __name__ == "__main__":
    unittest.main()

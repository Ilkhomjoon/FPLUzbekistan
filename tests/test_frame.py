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
                self.assertEqual(img.width, 1140)
            self.assertGreater(Path(out).stat().st_size, 10_000)


class PosterTest(unittest.TestCase):
    """Yangi infografikalar (bot/posters.py): chegaraviy ma'lumotda ham chiziladi."""

    def draw(self, fn):
        with tempfile.TemporaryDirectory() as tmp:
            out = fn(Path(tmp) / "x.png")
            with Image.open(out) as img:
                self.assertEqual(img.width, 1140)
                return img.height

    def test_race_with_one_gameweek_long_names_and_code(self):
        runners = [charts.Runner("Juda uzun ismli menejer " * 3, [i + 1], ("1 234", "99", "1 234 567", "-120", "-340", "-560"),
                                 "Juda uzun jamoa nomi " * 3) for i in range(6)]
        short = self.draw(lambda p: charts.race_chart(p, "Poyga", "GW1", [1], runners[:1]))
        tall = self.draw(lambda p: charts.race_chart(p, "Poyga", "GW1", [1], runners, code="abc123"))
        self.assertGreater(tall, short)

    def test_race_with_full_season(self):
        gws = list(range(1, 39))
        runners = [charts.Runner(f"M{i}", [(i + g) % 6 + 1 for g in gws], ("1", "2", "3", "4", "5", "6")) for i in range(6)]
        self.draw(lambda p: charts.race_chart(p, "Poyga", "GW1—GW38", gws, runners))

    def test_compare_without_trend_and_with_zero_metric(self):
        metrics = [charts.Metric("Ochko / 90", 5.0, 0.0, 6.0), charts.Metric("xG / 90", 0.0, 0.0, 0.0),
                   charts.Metric("Juda uzun ko'rsatkich nomi shu yerda", 1.0, 2.0, 2.0)]
        plain = self.draw(lambda p: charts.comparison_chart(p, "A vs B", "", "Juda uzun ismli futbolchi", "B", metrics))
        trend = self.draw(lambda p: charts.comparison_chart(p, "A vs B", "izoh", "A", "B", metrics, gws=[1, 2, 3],
                                                            series_a=[0, 12, 5], series_b=[2, 2, 15]))
        self.assertGreater(trend, plain)

    def test_movers_with_many_rows(self):
        rows = [charts.Move(f"Futbolchi {i}", before=i, now=i * 3 + 5, other=i * 2, cells=("£5.0M", "20.0%", "8.0%", "7"))
                for i in range(10)]
        self.draw(lambda p: charts.movers_chart(p, "Yetakchilar", "izoh", rows))

    def test_classic_style_still_works(self):
        with patch.object(charts, "STYLE", "classic"):
            self.draw(lambda p: charts.movers_chart(p, "T", "", [charts.Move("A", 1, 9, 3, ("£5.0M", "9.0%", "3.0%", "2"))]))


if __name__ == "__main__":
    unittest.main()

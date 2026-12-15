"""Chart ostidagi reklama tasmasi (bot/ads.py)."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from bot import ads


def chart(tmp: str, size=(1140, 1260)) -> Path:
    path = Path(tmp) / "chart.png"
    Image.new("RGB", size, (18, 22, 28)).save(path)
    return path


class AdStripTest(unittest.TestCase):
    def test_empty_folder_shows_placeholder_and_keeps_width(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(ads, "ADS_DIR", Path(tmp) / "yoq"):
            path = chart(tmp)
            ads.add_strip(path)
            w, h = Image.open(path).size
            self.assertEqual(w, 1140)
            self.assertGreater(h, 1260 + round(1140 * ads.STRIP_H))      # pastga uzaydi

    def test_sponsors_stand_side_by_side(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "ads"
            folder.mkdir()
            for i, colour in enumerate(((200, 30, 40), (20, 40, 160), (10, 120, 60), (240, 200, 0))):
                Image.new("RGB", (300, 100), colour).save(folder / f"0{i}.png")
            (folder / "buzuq.png").write_bytes(b"rasm emas")
            (folder / "izoh.txt").write_text("rasm emas")
            with patch.object(ads, "ADS_DIR", folder):
                self.assertEqual(len(ads.files()), 5)                    # matn fayli kirmaydi
                path = chart(tmp)
                ads.add_strip(path)                                      # buzuq rasm yiqitmaydi
            img = Image.open(path).convert("RGB")
            side, strip_h = round(1140 * ads.SIDE), round(1140 * ads.STRIP_H)
            y = 1260 + round(strip_h * 0.28) + strip_h // 2
            cell = (1140 - 2 * side) / 5
            self.assertEqual(img.getpixel((side + round(cell * 0.5), y)), (200, 30, 40))
            self.assertEqual(img.getpixel((side + round(cell * 1.5), y)), (20, 40, 160))

    def test_can_be_switched_off(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(ads, "ENABLED", False):
            path = chart(tmp)
            ads.add_strip(path)
            self.assertEqual(Image.open(path).size, (1140, 1260))


if __name__ == "__main__":
    unittest.main()

"""Chart ostidagi reklama tasmasi — homiylar qatori.

Chart kodi o'zgarmaydi: tayyor PNG pastga uzaytiriladi va tasma o'sha yerga
chiziladi. Rasmlar `assets/ads/` papkasidan olinadi (fayl nomi bo'yicha tartibda);
papka bo'sh bo'lsa — "Sizning reklamangiz uchun joy" yozuvi chiqadi, shunda
reklama beruvchi joy borligini ko'radi.

fpl-analytics botidagi kartalar bilan bir xil qoida (tgbot/cards.py, `_with_ad`):
logo butun ko'rinadi, katakni to'ldirib yubormaydi, kataklar orasida ingichka chiziq.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

from . import config

log = logging.getLogger(__name__)

ADS_DIR = Path(os.getenv("CHART_ADS_DIR", config.ROOT / "assets" / "ads"))
ENABLED = os.getenv("CHART_ADS", "1").strip().lower() not in ("0", "false", "no", "off")
MAX_ADS = 6          # bir qatorda ko'pi bilan shuncha homiy
FILL_UNTIL = 3       # bundan kam bo'lsa, oxirida bitta bo'sh joy ham ko'rinadi
STRIP_H = 0.085      # tasma balandligi — rasm eniga nisbatan
SIDE = 0.045         # chet bo'shlig'i — rasm eniga nisbatan
LOGO_BOX = (0.66, 0.54)   # logo katakning eng ko'pi shuncha qismini egallaydi (eni, bo'yi)
PLACEHOLDER = "Sizning reklamangiz uchun joy"
TAG = "REKLAMA"
EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")


def files() -> list[Path]:
    if not ADS_DIR.is_dir():
        return []
    return sorted(f for f in ADS_DIR.iterdir() if f.suffix.lower() in EXTENSIONS)[:MAX_ADS]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Barlow Condensed Bold (assets/fonts); u bo'lmasa — matplotlib bilan keladigan DejaVu Sans Bold."""
    try:
        return ImageFont.truetype(str(config.ROOT / "assets" / "fonts" / "BarlowCondensed-Bold.ttf"),
                                  round(size * 1.25))
    except OSError:
        pass
    try:
        from matplotlib import font_manager
        return ImageFont.truetype(font_manager.findfont("DejaVu Sans:bold"), size)
    except Exception:                      # shrift topilmasa ham post to'xtab qolmasin
        return ImageFont.load_default()


def _cell(path: Path, w: int, h: int) -> Image.Image:
    """Bitta homiy katagi: fon — rasmning chet rangi, logo o'rtada va kesilmaydi."""
    ad = Image.open(path).convert("RGBA")
    flat = Image.new("RGBA", ad.size, (255, 255, 255, 255))
    flat.alpha_composite(ad)
    ad = flat.convert("RGB")
    # to'rt burchagi bir xil rangda bo'lsa — katak foni o'sha, aks holda oq (shaffof logo katakni bo'yab qo'ymasin)
    corners = [ad.getpixel((x, y)) for x in (min(2, ad.width - 1), max(0, ad.width - 3))
               for y in (min(2, ad.height - 1), max(0, ad.height - 3))]
    plain = all(abs(p - q) <= 12 for c in corners[1:] for p, q in zip(c, corners[0]))
    cell = Image.new("RGB", (w, h), corners[0] if plain else (255, 255, 255))
    wide = 0.80 if ad.width > 4 * ad.height else LOGO_BOX[0]      # cho'zinchoq logo mayda chiqmasin
    k = min(w * wide / ad.width, h * LOGO_BOX[1] / ad.height)
    ad = ad.resize((max(1, round(ad.width * k)), max(1, round(ad.height * k))), Image.LANCZOS)
    cell.paste(ad, ((w - ad.width) // 2, (h - ad.height) // 2))
    return cell


def _mix(a: tuple, b: tuple, t: float) -> tuple:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def render(width: int, surface="#12161c", ink="#f0efec", grid="#333a44") -> Image.Image:
    """Tasmaning o'zi — burchaklari yumaloq RGBA rasm (eni `width`). Ranglar hex yoki (r, g, b)."""
    bg, fg, line = (ImageColor.getrgb(c) if isinstance(c, str) else tuple(c) for c in (surface, ink, grid))
    sw = width
    strip_h = round(sw * STRIP_H / (1 - 2 * SIDE))
    ads = files()
    cells = len(ads) + (1 if len(ads) < FILL_UNTIL else 0)
    cw = sw / cells
    strip = Image.new("RGB", (sw, strip_h), _mix(bg, fg, 0.06))
    for i, f in enumerate(ads):
        try:
            strip.paste(_cell(f, round(cw * (i + 1)) - round(cw * i), strip_h), (round(cw * i), 0))
        except (OSError, ValueError):
            log.warning("Reklama rasmi ochilmadi: %s", f.name)
    d = ImageDraw.Draw(strip, "RGBA")
    for i in range(1, len(ads)):                       # kataklar orasida ingichka chiziq
        x = round(cw * i)
        d.line((x, strip_h * 0.18, x, strip_h * 0.82), fill=(128, 128, 140, 90), width=1)
    if len(ads) < cells:                               # bo'sh joy
        x0 = round(cw * len(ads))
        fw = sw - x0
        edge = _mix(bg, fg, 0.38)
        dash = max(8, round(sw * 0.011))
        for x in range(x0 + 2 * dash, sw - 2 * dash, 2 * dash):   # uzuq-uzuq hoshiya
            d.line((x, 2, x + dash, 2), fill=edge, width=2)
            d.line((x, strip_h - 3, x + dash, strip_h - 3), fill=edge, width=2)
        wide = fw > sw * 0.55
        tag_font = _font(round(strip_h * 0.20))
        tag_w = d.textlength(TAG, font=tag_font) + strip_h * 0.30
        if wide:
            box = (x0 + strip_h * 0.28, strip_h * 0.33, x0 + strip_h * 0.28 + tag_w, strip_h * 0.67)
            d.rounded_rectangle(box, radius=round(strip_h * 0.17), fill=edge)
            d.text(((box[0] + box[2]) / 2, strip_h / 2), TAG, font=tag_font, fill=bg, anchor="mm")
        room = fw - (2 * (tag_w + strip_h * 0.5) if wide else strip_h * 0.4)
        size = round(strip_h * 0.30)
        while size > 10 and d.textlength(PLACEHOLDER, font=_font(size)) > room:
            size -= 1
        d.text((x0 + fw / 2, strip_h / 2), PLACEHOLDER, font=_font(size), fill=fg, anchor="mm")

    radius = round(strip_h * 0.26)
    mask = Image.new("L", strip.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, strip_h - 1), radius, fill=255)
    out = strip.convert("RGBA")
    out.putalpha(mask)
    ImageDraw.Draw(out).rounded_rectangle((0, 0, sw - 1, strip_h - 1), radius, outline=line + (255,), width=2)
    return out


def add_strip(path: str | Path, surface: str = "#12161c", ink: str = "#f0efec",
              grid: str = "#333a44") -> Path:
    """Tayyor PNG ostiga reklama tasmasini qo'shadi (faylni o'z joyida qayta yozadi)."""
    path = Path(path)
    if not ENABLED:
        return path
    chart = Image.open(path).convert("RGB")
    w, h = chart.size
    side = round(w * SIDE)
    strip = render(w - 2 * side, surface, ink, grid)
    gap = round(strip.height * 0.28)
    img = Image.new("RGB", (w, h + strip.height + 2 * gap), ImageColor.getrgb(surface))
    img.paste(chart, (0, 0))
    img.paste(strip, (side, h + gap), strip)
    img.save(path)
    return path

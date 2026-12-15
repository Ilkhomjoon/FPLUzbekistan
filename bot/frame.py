"""Chart rasmining "ramkasi" — fpl-analytics botidagi "Matchday" kartalari uslubida.

Matplotlib faqat grafik va jadvalni chizadi (shaffof fonda). Qolgani shu yerda,
Pillow bilan yig'iladi:

    · fon — to'q binafsha, ikki yorug'lik dog'i bilan;
    · tepada butun enli binafsha tasma: logotip va (bo'lsa) o'ngda belgi;
    · sarlavha (Unbounded) va izoh;
    · yumaloq panel — ichida matplotlib chizgan qism;
    · ostida homiylar qatori (bot/ads.py).

Sarlavha matplotlib da emas: uning shriftlarida o'zgaruvchan (variable) shrift
og'irligi ishlamaydi, Pillow da esa ishlaydi.
"""
from __future__ import annotations

import io
import os
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from . import ads, config

FONTS = config.ROOT / "assets" / "fonts"
# Ikki mavzu: "dark" (standart — post kechqurun chiqadi) va "light" (oq fon). Muhitdan: CHART_THEME=light
THEMES = {
    "dark": dict(bg=(11, 7, 24), panel=(23, 17, 43), line=(48, 38, 86), ink=(247, 245, 255),
                 muted=(176, 166, 214), glow=((58, 28, 128), (0, 74, 58), (44, 22, 104))),
    "light": dict(bg=(240, 236, 251), panel=(255, 255, 255), line=(224, 216, 242), ink=(23, 15, 51),
                  muted=(117, 106, 156), glow=((214, 198, 255), (196, 244, 226), (226, 214, 255))),
}
THEME = os.getenv("CHART_THEME", "dark").strip().lower()


def theme(name: str | None = None) -> dict:
    return THEMES.get(name or THEME, THEMES["dark"])


MINT, CYAN, DEEP = (0, 245, 160), (34, 211, 255), (23, 15, 51)
HEADER = 0.118       # tasma balandligi — rasm eniga nisbatan
SIDE = 0.045


def font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """`title` — Unbounded (qalin), `text` — Barlow Condensed SemiBold, `tag` — Barlow Condensed ExtraBold."""
    try:
        if kind == "title":
            f = ImageFont.truetype(str(FONTS / "Unbounded.ttf"), size)
            f.set_variation_by_axes([800])
            return f
        name = "BarlowCondensed-ExtraBold.ttf" if kind == "tag" else "BarlowCondensed-SemiBold.ttf"
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:                         # shrift fayli yo'q — post baribir chiqsin
        return ImageFont.load_default()


def _gradient(size: tuple[int, int], left: tuple, right: tuple) -> Image.Image:
    w, h = size
    ramp = Image.linear_gradient("L").rotate(90, expand=True).resize((w, h))
    return Image.composite(Image.new("RGB", size, right), Image.new("RGB", size, left), ramp)


def _background(w: int, h: int, t: dict) -> Image.Image:
    img = Image.new("RGB", (w, h), t["bg"])
    d = ImageDraw.Draw(img)
    violet, mint, violet2 = t["glow"]
    d.ellipse((-w * .30, h * .08, w * .46, h * .08 + w * .78), fill=violet)
    d.ellipse((w * .62, h * .46, w * 1.28, h * .46 + w * .70), fill=mint)
    d.ellipse((-w * .32, h - w * .62, w * .34, h + w * .04), fill=violet2)
    return img.filter(ImageFilter.GaussianBlur(w * .15))


def _header(img: Image.Image, w: int, hh: int, tag: str = "") -> None:
    band = _gradient((w, hh), (27, 11, 77), (96, 36, 222))
    glow = Image.new("RGB", (w, hh), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((w * .60, -hh * 1.5, w * 1.14, hh * .95), fill=(16, 150, 190))
    gd.ellipse((-w * .20, hh * .4, w * .30, hh * 2.6), fill=(170, 36, 110))
    band = ImageChops.screen(band, glow.filter(ImageFilter.GaussianBlur(w * .065)))
    lines = Image.new("L", (w, hh), 0)
    ld = ImageDraw.Draw(lines)
    for x in range(round(w * .46), w, round(w * .024)):
        ld.line((x + hh * .35, 0, x, hh), fill=16, width=2)
    band = ImageChops.add(band, Image.merge("RGB", (lines, lines, lines)))
    mask = Image.new("L", (w, hh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, -hh, w - 1, hh - 1), round(hh * .30), fill=255)
    img.paste(band, (0, 0), mask)
    side = round(w * SIDE)
    logo_file = Path(config.CHART_LOGO)
    if logo_file.is_file():
        logo = Image.open(logo_file).convert("RGBA")
        k = hh * .66 / logo.height
        logo = logo.resize((round(logo.width * k), round(logo.height * k)), Image.LANCZOS)
        img.paste(logo, (side, (hh - logo.height) // 2), logo)
    if tag:
        d = ImageDraw.Draw(img)
        f = font("tag", round(hh * .27))
        tw = round(d.textlength(tag, font=f) + hh * .34)
        th = round(hh * .36)
        pill = _gradient((tw, th), MINT, CYAN)
        pmask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(pmask).rounded_rectangle((0, 0, tw - 1, th - 1), th // 2, fill=255)
        img.paste(pill, (w - side - tw, (hh - th) // 2), pmask)
        d.text((w - side - tw / 2, hh / 2), tag, font=f, fill=DEEP, anchor="mm")


def compose(body: Image.Image, out_path: str | Path, title: str, subtitle: str = "",
            tag: str = "", theme_name: str | None = None) -> Path:
    """Matplotlib chizgan shaffof `body` ni ramkaga joylab, PNG qilib saqlaydi."""
    t = theme(theme_name)
    PANEL, LINE, INK, MUTED = t["panel"], t["line"], t["ink"], t["muted"]
    body = body.convert("RGBA")
    w = body.width
    side, hh = round(w * SIDE), round(w * HEADER)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))

    size = round(w * .043)                                  # sarlavha eniga sig'guncha kichrayadi
    while size > 16 and probe.textlength(title, font=font("title", size)) > w - 2 * side:
        size -= 1
    tf = font("title", size)
    sf = font("text", round(w * .0265))
    sub_lines = [line.strip() for line in (subtitle or "").splitlines() if line.strip()]
    sub_step = round(w * .036)
    title_top = hh + round(w * .040)
    title_h = round(size * 1.25)
    panel_top = title_top + title_h + (round(w * .012) + sub_step * len(sub_lines) if sub_lines else 0) + round(w * .030)
    pad = round(w * .012)
    panel_h = body.height + 2 * pad
    strip = ads.render(w - 2 * side, PANEL, INK, LINE) if ads.ENABLED else None
    gap = round(w * .026)
    total = panel_top + panel_h + (gap + strip.height if strip else 0) + gap

    img = _background(w, total, t)
    _header(img, w, hh, tag)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((w / 2, title_top + title_h / 2), title, font=tf, fill=INK, anchor="mm")
    y = title_top + title_h + round(w * .012) + sub_step // 2
    for line in sub_lines:
        text = line
        while len(text) > 4 and d.textlength(text, font=sf) > w - 2 * side:
            text = text[:-2].rstrip() + "…"
        d.text((w / 2, y), text, font=sf, fill=MUTED, anchor="mm")
        y += sub_step

    radius = round(w * .028)
    d.rounded_rectangle((side // 2, panel_top, w - side // 2, panel_top + panel_h), radius,
                        fill=PANEL, outline=LINE, width=2)
    img.paste(body, (0, panel_top + pad), body)
    if strip:
        img.paste(strip, (side, panel_top + panel_h + gap), strip)
    out_path = Path(out_path)
    img.save(out_path)
    return out_path


def body_image(fig, crop: tuple[float, float]) -> Image.Image:
    """Figurani shaffof fonda chizib, tepasi va pastidan bo'sh joyni qirqadi.

    `crop` = (tepadan qoladigan chegara, pastdan qirqiladigan chegara) — figura
    balandligining ulushi (0 — past, 1 — tepa), matplotlib koordinatalaridagidek.
    """
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True)
    image = Image.open(io.BytesIO(buf.getvalue())).convert("RGBA")
    top, bottom = crop
    return image.crop((0, round(image.height * (1 - top)), image.width, round(image.height * (1 - bottom))))

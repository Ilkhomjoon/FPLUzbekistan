"""Kanal postlari uchun infografika — to'liq Pillow bilan chiziladi (matplotlib emas).

Uchta poster, har biri o'z ma'lumotiga mos shaklda (egasi: "yangicha dizayn"):

    · poyga      — yorug' (glow) chiziqli o'rinlar grafigi va reyting qatorlari;
    · solishtirish — "VS" sarlavhasi, markazdan ikki tomonga o'sadigan ustunlar
                     (kim qaysi ko'rsatkichda oldinda — bir qarashda), turlar bo'yicha
                     ochko kataklari;
    · top-1000   — "trend" ro'yxati: har futbolchi uchun o'sish (+24.4) va egalik
                   yo'li (oldin → hozir), umumiy egalik belgisi bilan.

Ma'lumot `charts.py` dagi o'sha sinflarda keladi (Runner, Metric, Move) — chaqiruvchi
kod o'zgarmaydi. Ramka (fon, tasma, sarlavha, homiylar qatori) — `frame.canvas`.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFilter

from . import frame

W = 1140
SIDE = 46
MINT, CYAN, PINK, GOLD, VIOLET = (0, 245, 160), (34, 211, 255), (255, 92, 143), (255, 200, 87), (139, 92, 255)
SERIES = (MINT, CYAN, GOLD, PINK, (167, 139, 250), (255, 145, 102))


def _rgb(colour) -> tuple:
    return ImageColor.getrgb(colour) if isinstance(colour, str) else tuple(colour)


def _mix(a, b, t: float) -> tuple:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _fit(d: ImageDraw.ImageDraw, text: str, font, width: float) -> str:
    if d.textlength(text, font=font) <= width:
        return text
    while len(text) > 1 and d.textlength(text + "…", font=font) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def _shrink(d, text: str, kind: str, size: int, width: float, low: int = 14):
    """Eniga sig'guncha kichrayadigan shrift."""
    while size > low and d.textlength(text, font=frame.font(kind, size)) > width:
        size -= 1
    return frame.font(kind, size)


def _panel(d: ImageDraw.ImageDraw, box, t: dict, radius: int = 30, fill=None) -> None:
    d.rounded_rectangle(box, radius, fill=fill or t["panel"], outline=t["line"], width=2)


def _hbar(img: Image.Image, box, left, right, radius: int | None = None) -> None:
    """Gorizontal gradientli yumaloq ustun."""
    x0, y0, x1, y1 = (round(v) for v in box)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    tile = frame._gradient((x1 - x0, y1 - y0), left, right)
    mask = Image.new("L", tile.size, 0)
    r = min(radius if radius is not None else (y1 - y0) // 2, (x1 - x0) // 2)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), r, fill=255)
    img.paste(tile, (x0, y0), mask)


def _glow(img: Image.Image, draw_fn, blur: int = 9, strength: float = 0.85) -> None:
    """`draw_fn(draw)` chizgan narsani avval xiralashtirib (shu'la), keyin aniq qilib qo'yadi."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    soft = layer.filter(ImageFilter.GaussianBlur(blur))
    soft.putalpha(soft.getchannel("A").point(lambda v: round(v * strength)))
    img.paste(soft, (0, 0), soft)
    img.paste(layer, (0, 0), layer)


# ============================================================================ poyga
def race(out_path: str | Path, title: str, subtitle: str, gws: list[int], runners: list,
         heads: tuple[str, ...], code: str = "", tag: str = "POYGA") -> Path:
    """Liga yetakchilari poygasi. `heads` — `Runner.cells` ustunlarining nomi (6 ta)."""
    t = frame.theme()
    n = len(runners)
    series = SERIES_LIGHT if frame.THEME == "light" else SERIES
    chart_h = 150 + n * 74
    row_h, head_h = 96, 58
    board_h = head_h + n * row_h + 26
    code_h = 86 if code else 0
    content = chart_h + 26 + board_h + code_h
    img, top = frame.canvas(W, content, title, subtitle, tag)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- o'rinlar grafigi
    x0, x1 = SIDE, W - SIDE
    _panel(d, (x0, top, x1, top + chart_h), t)
    px0, px1 = x0 + 86, x1 - 250                      # chiziqlar maydoni; o'ngda ism uchun joy
    py0, py1 = top + 58, top + chart_h - 76
    span = max(1, len(gws) - 1)
    gx = lambda i: px0 + (px1 - px0) * (i / span if len(gws) > 1 else 0.5)
    ry = lambda rank: py0 + (py1 - py0) * ((rank - 1) / max(1, n - 1) if n > 1 else 0.5)
    rank_f, tick_f = frame.font("b", 30), frame.font("sb", 25)
    for rank in range(1, n + 1):
        d.line((px0 - 12, ry(rank), px1 + 12, ry(rank)), fill=t["line"], width=2)
        d.text((x0 + 46, ry(rank)), str(rank), font=rank_f, fill=t["muted"], anchor="mm")
    probe = d.textlength(str(max(gws)), font=tick_f)
    step = max(1, round(probe * 2.0 / max(1.0, (px1 - px0) / span) + 0.499))
    shown = set(gws[::-1][::step])                      # oxirgi tur doim ko'rinadi
    d.text((x0 + 46, py1 + 46), "GW", font=frame.font("xb", 24), fill=t["muted"], anchor="mm")
    for i, gw in enumerate(gws):
        if gw in shown:
            d.text((gx(i), py1 + 46), str(gw), font=tick_f, fill=t["muted"], anchor="mm")

    frame.watermark(img, (px0 + px1) / 2, (py0 + py1) / 2, 420)
    d = ImageDraw.Draw(img, "RGBA")

    def path(ranks: list[int]) -> list[tuple]:
        pts = []
        for i in range(len(ranks) - 1):                 # tekis S-egri: o'rin almashganda keskin sinmaydi
            ax, ay, bx, by = gx(i), ry(ranks[i]), gx(i + 1), ry(ranks[i + 1])
            for k in range(20):
                u = k / 20
                e = u * u * (3 - 2 * u)
                pts.append((ax + (bx - ax) * u, ay + (by - ay) * e))
        pts.append((gx(len(ranks) - 1), ry(ranks[-1])))
        return pts

    for runner, colour in reversed(list(zip(runners, series))):       # yetakchi eng ustida
        pts = path(runner.ranks) if len(runner.ranks) > 1 else [(gx(0), ry(runner.ranks[0]))] * 2
        _glow(img, lambda g, pts=pts, colour=colour: g.line(pts, fill=colour + (255,), width=7, joint="curve"),
              blur=10, strength=0.7 if frame.THEME != "light" else 0.25)
    d = ImageDraw.Draw(img, "RGBA")
    label_f = frame.font("xb", 30)
    for runner, colour in zip(runners, series):
        for i, rank in enumerate(runner.ranks[:-1]):
            d.ellipse((gx(i) - 6, ry(rank) - 6, gx(i) + 6, ry(rank) + 6), fill=colour, outline=t["panel"], width=2)
        ex, ey = gx(len(runner.ranks) - 1), ry(runner.ranks[-1])
        d.ellipse((ex - 13, ey - 13, ex + 13, ey + 13), fill=colour, outline=t["panel"], width=4)
        name = _fit(d, (runner.label or runner.name).strip(), label_f, x1 - 22 - (ex + 26))
        d.text((ex + 26, ey), name, font=label_f, fill=colour, anchor="lm")

    # ---- reyting qatorlari
    y = top + chart_h + 26
    _panel(d, (x0, y, x1, y + board_h), t)
    cols = (x0 + 462, x0 + 584, x0 + 722)               # Jami, Oxirgi tur, Overall o'rni
    gaps = (x0 + 884, x0 + 950, x0 + 1012)              # yetakchidan ortda: uch ustun
    hf = frame.font("sb", 22)
    flat = [h.replace("\n", " ") for h in heads]
    for cx, head in zip(cols, flat[:3]):
        d.text((cx, y + 34), head.upper(), font=hf, fill=t["muted"], anchor="mm")
    d.text(((gaps[0] + gaps[2]) / 2, y + 20), "YETAKCHIDAN ORTDA", font=frame.font("sb", 18), fill=t["muted"],
           anchor="mm")
    for cx, head in zip(gaps, ("LIGA", "UZB", "OVERALL")):
        d.text((cx, y + 42), head, font=frame.font("sb", 18), fill=t["muted"], anchor="mm")
    ry0 = y + head_h
    for i, (runner, colour) in enumerate(zip(runners, series)):
        top_y = ry0 + i * row_h
        box = (x0 + 16, top_y + 6, x1 - 16, top_y + row_h - 6)
        d.rounded_rectangle(box, 22, fill=_mix(t["panel"], colour, 0.10 if i == 0 else 0.045))
        d.rounded_rectangle((box[0], box[1], box[0] + 10, box[3]), 5, fill=colour)
        mid = (box[1] + box[3]) / 2
        if i == 0:                                      # yetakchi — gradientli nishon
            _hbar(img, (x0 + 44, mid - 28, x0 + 100, mid + 28), MINT, CYAN, 28)
            d = ImageDraw.Draw(img, "RGBA")
            d.text((x0 + 72, mid), "1", font=frame.font("title", 28), fill=(11, 7, 24), anchor="mm")
        else:
            d.ellipse((x0 + 44, mid - 28, x0 + 100, mid + 28), outline=colour, width=3)
            d.text((x0 + 72, mid), str(i + 1), font=frame.font("title", 24), fill=t["ink"], anchor="mm")
        nf = _shrink(d, runner.name, "xb", 40, cols[0] - 70 - (x0 + 120), 24)
        d.text((x0 + 120, mid - (13 if runner.label else 0)), _fit(d, runner.name, nf, cols[0] - 70 - (x0 + 120)),
               font=nf, fill=t["ink"], anchor="lm")
        if runner.label:
            lf = frame.font("sb", 22)
            d.text((x0 + 121, mid + 24), _fit(d, runner.label, lf, cols[0] - 70 - (x0 + 120)), font=lf,
                   fill=t["muted"], anchor="lm")
        cells = tuple(runner.cells) + ("",) * 6
        d.text((cols[0], mid), cells[0], font=_shrink(d, cells[0], "title", 34, 120), fill=t["ink"], anchor="mm")
        d.text((cols[1], mid), cells[1], font=frame.font("xb", 34), fill=colour, anchor="mm")
        d.text((cols[2], mid), cells[2], font=_shrink(d, cells[2], "b", 30, 130), fill=t["ink"], anchor="mm")
        for cx, text in zip(gaps, cells[3:6]):
            d.text((cx, mid), text, font=_shrink(d, text, "b", 27, 60), fill=t["muted"], anchor="mm")
    if code:
        cy = y + board_h + 26 + 30
        label = "LIGA KODI"
        lf, cf = frame.font("sb", 24), frame.font("title", 30)
        total = d.textlength(label, font=lf) + 22 + d.textlength(code, font=cf) + 48
        bx = (W - total) / 2
        d.text((bx, cy), label, font=lf, fill=t["muted"], anchor="lm")
        cx0 = bx + d.textlength(label, font=lf) + 22
        d.rounded_rectangle((cx0, cy - 28, cx0 + d.textlength(code, font=cf) + 48, cy + 28), 28,
                            outline=MINT if frame.THEME != "light" else (0, 168, 107), width=3)
        d.text((cx0 + 24, cy), code, font=cf, fill=t["ink"], anchor="lm")
    return frame.save(img, out_path)


SERIES_LIGHT = ((0, 168, 107), (10, 134, 194), (214, 138, 0), (220, 36, 104), (124, 77, 255), (226, 112, 63))


# ====================================================================== solishtirish
def _heat(points: int, colour: tuple, t: dict) -> tuple[tuple, tuple]:
    """Ochko katagining rangi: ko'p ochko — to'yingan, kam — xira. (fon, yozuv)."""
    k = 0.10 if points <= 2 else 0.30 if points <= 5 else 0.62 if points <= 9 else 1.0
    fill = _mix(t["panel"], colour, k)
    dark = (11, 7, 24)
    return fill, (dark if k >= 0.62 else t["ink"])


def compare(out_path: str | Path, title: str, subtitle: str, name_a: str, name_b: str, metrics: list,
            gws: list[int] | None = None, series_a: list[int] | None = None,
            series_b: list[int] | None = None, trend_title: str = "", tag: str = "SOLISHTIRISH") -> Path:
    """Ikki futbolchi: VS sarlavhasi, qarama-qarshi ustunlar, turlar bo'yicha ochko kataklari."""
    t = frame.theme()
    light = frame.THEME == "light"
    ca, cb = ((0, 168, 107), (220, 36, 104)) if light else (MINT, PINK)
    trend = bool(gws and series_a and series_b)
    vs_h, row_h = 190, 92
    met_h = 34 + len(metrics) * row_h + 20
    form_h = 262 if trend else 0
    content = vs_h + 24 + met_h + (24 + form_h if trend else 0)
    img, top = frame.canvas(W, content, "", subtitle, tag)          # sarlavha o'rnida — VS bloki
    d = ImageDraw.Draw(img, "RGBA")
    x0, x1, mid = SIDE, W - SIDE, W // 2

    # ---- VS bloki: ikki yarim, o'rtada doira
    half = (x1 - x0 - 16) // 2
    for bx, colour, name, align in ((x0, ca, name_a, "l"), (x1 - half, cb, name_b, "r")):
        tile = frame._gradient((half, vs_h), _mix(t["panel"], colour, 0.30 if align == "l" else 0.06),
                               _mix(t["panel"], colour, 0.06 if align == "l" else 0.30))
        mask = Image.new("L", tile.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, half - 1, vs_h - 1), 34, fill=255)
        img.paste(tile, (bx, top), mask)
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle((bx, top, bx + half, top + vs_h), 34, outline=_mix(t["line"], colour, 0.45), width=2)
        room = half - 120
        nf = _shrink(d, name, "title", 52, room, 22)
        tx = bx + 40 if align == "l" else bx + half - 40
        d.text((tx, top + vs_h / 2 - 8), _fit(d, name, nf, room), font=nf, fill=t["ink"],
               anchor="lm" if align == "l" else "rm")
        d.rounded_rectangle((tx - (0 if align == "l" else 120), top + vs_h - 44, tx + (120 if align == "l" else 0),
                             top + vs_h - 36), 4, fill=colour)
    r = 54
    _hbar(img, (mid - r, top + vs_h / 2 - r, mid + r, top + vs_h / 2 + r), (96, 36, 222), (139, 92, 255), r)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((mid - r, top + vs_h / 2 - r, mid + r, top + vs_h / 2 + r), outline=t["bg"], width=8)
    d.text((mid, top + vs_h / 2), "VS", font=frame.font("title", 36), fill=(255, 255, 255), anchor="mm")

    # ---- ko'rsatkichlar: markazdan ikki tomonga o'sadigan ustunlar
    y = top + vs_h + 24
    _panel(d, (x0, y, x1, y + met_h), t)
    frame.watermark(img, mid, y + met_h / 2, 460, 0.07)
    d = ImageDraw.Draw(img, "RGBA")
    gap = 112                                           # markazdagi yorliq uchun joy (yarim eni)
    track = (x1 - 150) - (mid + gap)                    # bir tomondagi ustunning to'liq uzunligi
    wins = [0, 0]
    for i, m in enumerate(metrics):
        cy = y + 34 + i * row_h + row_h // 2
        lead_a, lead_b = m.a > m.b, m.b > m.a
        wins[0] += lead_a
        wins[1] += lead_b
        lf = _shrink(d, m.label, "sb", 27, 2 * gap - 16, 16)
        d.text((mid, cy), m.label, font=lf, fill=t["muted"], anchor="mm")
        for side, value, colour, lead in ((-1, m.a, ca, lead_a), (1, m.b, cb, lead_b)):
            inner = mid + side * gap
            outer = inner + side * track
            d.rounded_rectangle((min(inner, outer), cy - 15, max(inner, outer), cy + 15), 15,
                                fill=_mix(t["panel"], t["ink"], 0.07))
            length = max(30, track * m.share(value))
            end = inner + side * length
            soft = _mix(t["panel"], colour, 0.55)
            a, b = (soft, colour) if side > 0 else (colour, soft)
            if not lead and (lead_a or lead_b):         # yutqazgan tomon — xiraroq
                a, b = _mix(t["panel"], a, 0.55), _mix(t["panel"], b, 0.55)
            _hbar(img, (min(inner, end), cy - 15, max(inner, end), cy + 15), a, b, 15)
            d = ImageDraw.Draw(img, "RGBA")
            text = m.fmt.format(value)
            vf = frame.font("title", 30 if lead else 25)
            d.text((outer + side * 20, cy), text, font=vf, fill=t["ink"] if lead or not (lead_a or lead_b) else t["muted"],
                   anchor="lm" if side > 0 else "rm")

    # ---- turlar bo'yicha ochko kataklari
    if trend:
        y += met_h + 24
        _panel(d, (x0, y, x1, y + form_h), t)
        d.text((x0 + 34, y + 42), (trend_title or f"Oxirgi {len(gws)} turdagi ochkolar").upper(),
               font=frame.font("xb", 30), fill=t["ink"], anchor="lm")
        name_w = 210
        cx0, cx1 = x0 + 34 + name_w, x1 - 150
        k = len(gws)
        cell = min(96, (cx1 - cx0) / k - 10)
        step = (cx1 - cx0) / k
        gf = frame.font("sb", 22)
        for j, gw in enumerate(gws):
            d.text((cx0 + step * (j + .5), y + 86), f"GW{gw}", font=gf, fill=t["muted"], anchor="mm")
        for row, (name, values, colour) in enumerate(((name_a, series_a, ca), (name_b, series_b, cb))):
            cy = y + 138 + row * 72
            d.rounded_rectangle((x0 + 34, cy - 5, x0 + 44, cy + 5), 5, fill=colour)
            nf = frame.font("xb", 30)
            d.text((x0 + 56, cy), _fit(d, name, nf, name_w - 34), font=nf, fill=t["ink"], anchor="lm")
            for j, pts in enumerate(values[:k]):
                fill, ink = _heat(pts, colour, t)
                bx = cx0 + step * (j + .5)
                d.rounded_rectangle((bx - cell / 2, cy - 28, bx + cell / 2, cy + 28), 16, fill=fill)
                d.text((bx, cy), str(pts), font=frame.font("title", 26), fill=ink, anchor="mm")
            total = str(sum(values[:k]))
            d.text((x1 - 34, cy - 8), total, font=frame.font("title", 32), fill=colour, anchor="rm")
            d.text((x1 - 34, cy + 22), "JAMI", font=frame.font("sb", 18), fill=t["muted"], anchor="rm")
    return frame.save(img, out_path)


# =========================================================================== top-1000
def movers(out_path: str | Path, title: str, subtitle: str, rows: list, legend: tuple[str, str, str],
           heads: tuple[str, ...] = ("Narx", "Top-1000", "Umumiy", "Ochko"), tag: str = "TOP-1000") -> Path:
    """Top ro'yxatdagi egalik o'sishi — "trend" ro'yxati."""
    t = frame.theme()
    light = frame.THEME == "light"
    up, other = ((0, 168, 107), (220, 36, 104)) if light else (MINT, PINK)
    row_h = 142
    legend_h = 70
    content = legend_h + len(rows) * row_h + 12
    img, top = frame.canvas(W, content, title, subtitle, tag)
    d = ImageDraw.Draw(img, "RGBA")
    x0, x1 = SIDE, W - SIDE

    # ---- belgilar izohi
    lf = frame.font("sb", 25)
    items = ((legend[0], "ring"), (legend[1], "dot"), (legend[2], "diamond"))
    widths = [46 + d.textlength(text, font=lf) for text, _ in items]
    lx = (W - (sum(widths) + 56 * (len(items) - 1))) / 2
    cy = top + 28
    for (text, kind), width in zip(items, widths):
        if kind == "ring":
            d.ellipse((lx + 2, cy - 11, lx + 24, cy + 11), outline=t["muted"], width=4)
        elif kind == "dot":
            d.ellipse((lx + 2, cy - 11, lx + 24, cy + 11), fill=up)
        else:
            d.polygon([(lx + 13, cy - 13), (lx + 26, cy), (lx + 13, cy + 13), (lx, cy)], fill=other)
        d.text((lx + 38, cy), text, font=lf, fill=t["ink"], anchor="lm")
        lx += width + 56

    limit = max([r.now for r in rows] + [r.other for r in rows] + [1.0]) * 1.08
    bar0, bar1 = x0 + 34, x1 - 230                       # egalik shkalasi; o'ngda katta "+N" uchun joy
    px = lambda pct: bar0 + (bar1 - bar0) * max(0.0, min(1.0, pct / limit))
    for i, row in enumerate(rows):
        y = top + legend_h + i * row_h
        box = (x0, y, x1, y + row_h - 14)
        _panel(d, box, t, 28, fill=_mix(t["panel"], up, 0.07 if i == 0 else 0.0))
        if i == len(rows) // 2:                         # suv belgisi — o'rtadagi qatorda
            frame.watermark(img, W / 2 + 60, y + (row_h - 14) / 2, 360, 0.07)
            d = ImageDraw.Draw(img, "RGBA")
        d.text((x0 + 34, y + 40), f"{i + 1:02d}", font=frame.font("title", 24), fill=_mix(t["panel"], t["ink"], 0.45),
               anchor="lm")
        cells = tuple(row.cells) + ("",) * 4
        nf = frame.font("xb", 40)
        name = _fit(d, row.name, nf, bar1 - (x0 + 96) - 150)
        d.text((x0 + 96, y + 40), name, font=nf, fill=t["ink"], anchor="lm")
        nx = x0 + 96 + d.textlength(name, font=nf) + 16
        if cells[0]:
            pf = frame.font("b", 24)
            pw = d.textlength(cells[0], font=pf) + 24
            d.rounded_rectangle((nx, y + 23, nx + pw, y + 57), 17, fill=_mix(t["panel"], t["ink"], 0.10))
            d.text((nx + pw / 2, y + 40), cells[0], font=pf, fill=t["ink"], anchor="mm")
        # o'ngda: o'sish
        rise = f"+{row.rise:.1f}"
        d.text((x1 - 34, y + 46), rise, font=_shrink(d, rise, "title", 48, 180, 26), fill=up, anchor="rm")
        d.text((x1 - 34, y + 88), "O'SISH", font=frame.font("sb", 18), fill=t["muted"], anchor="rm")
        # egalik yo'li: oldin → hozir, romb — umumiy egalik
        by = y + 92
        d.rounded_rectangle((bar0, by - 7, bar1, by + 7), 7, fill=_mix(t["panel"], t["ink"], 0.08))
        a, b = px(row.before), px(row.now)
        _hbar(img, (min(a, b), by - 7, max(a, b), by + 7), _mix(t["panel"], up, 0.35), up, 7)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse((a - 12, by - 12, a + 12, by + 12), fill=t["panel"], outline=t["muted"], width=4)
        ox = px(row.other)
        d.polygon([(ox, by - 15), (ox + 15, by), (ox, by + 15), (ox - 15, by)], fill=other, outline=t["panel"])
        d.ellipse((b - 15, by - 15, b + 15, by + 15), fill=up, outline=t["panel"], width=4)
        vf = frame.font("b", 23)
        d.text((b + 22, by), cells[1] or f"{row.now:.1f}%", font=vf, fill=t["ink"], anchor="lm")
        if cells[3]:
            d.text((x1 - 34, y + 112), f"{heads[3].upper()} {cells[3]}", font=frame.font("sb", 18), fill=t["muted"],
                   anchor="rm")
    return frame.save(img, out_path)

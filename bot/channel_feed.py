"""Kanalning ochiq sahifasi (t.me/s/...) — oxirgi post qachon chiqqan.

Telegram Bot API'da "kanalning oxirgi postini ber" degan buyruq yo'q. Kanal
esa ochiq, va uning veb-ko'rinishida (t.me/s/FPLUzbekistan) har bir postning
aniq vaqti turadi. Bu usul HAMMA postni ko'radi: botnikini ham, admin qo'lda
chiqarganini ham, boshqa workflow'lar chiqarganini ham.

"Pinned" kabi xizmat xabarlari hisobga olinmaydi — ular post emas.

Sahifa ochilmasa yoki tuzilishi o'zgargan bo'lsa — None. Chaqiruvchi buni
"noma'lum" deb tushunadi va postni to'xtatmaydi: yangilikni yo'qotgandan
ko'ra, oraliq qoidasini bir marta buzgan yaxshi.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime

import requests

from . import config

log = logging.getLogger(__name__)

# Har bir post shu blok bilan boshlanadi
_WRAP = re.compile(r'<div class="tgme_widget_message_wrap')
# Xizmat xabari: ichki blokning klassida `service_message` bor
_SERVICE = re.compile(r'class="tgme_widget_message\b[^"]*\bservice_message\b')
# Post vaqti — sana havolasi ichidagi <time datetime="...">
_DATE = re.compile(r'tgme_widget_message_date[^>]*>\s*<time[^>]*\bdatetime="([^"]+)"')
USER_AGENT = "Mozilla/5.0 (compatible; FPLUzbekistanBot/1.0; +https://t.me/FPLUzbekistan)"


def page_url(tag: str | None = None) -> str:
    return "https://t.me/s/" + (tag or config.CHANNEL_TAG).lstrip("@")


def latest_post_time(html: str) -> datetime | None:
    """Sahifadagi eng so'nggi (xizmat xabari bo'lmagan) postning vaqti."""
    times: list[datetime] = []
    for block in _WRAP.split(html or "")[1:]:
        if _SERVICE.search(block):
            continue
        match = _DATE.search(block)
        if not match:
            continue
        try:
            times.append(datetime.fromisoformat(match.group(1)))
        except ValueError:
            continue
    return max(times) if times else None


def last_post_at(timeout: int = 15) -> datetime | None:
    """Kanaldagi oxirgi post vaqti (UTC bilan) yoki None — bilib bo'lmasa."""
    try:
        r = requests.get(page_url(), timeout=timeout, headers={"User-Agent": USER_AGENT})
        r.raise_for_status()
    except Exception as exc:
        log.warning("Kanal sahifasi ochilmadi (%s): %s", page_url(), exc)
        return None
    when = latest_post_time(r.text)
    if when is None:
        log.warning("Kanal sahifasida post vaqti topilmadi — tuzilishi o'zgargan "
                    "bo'lishi mumkin (%s).", page_url())
    return when

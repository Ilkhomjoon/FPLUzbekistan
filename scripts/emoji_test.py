"""Klub logotiplari (custom emoji) kanal postlarida ishlaydimi — sinov.

Telegram qoidasi (Bot API 9.4, 2026-yil 9-fevral): bot egasida Telegram
Premium bo'lsa, bot custom emoji'ni SHAXSIY chat, guruh va superguruhga
yuborgan xabarlarida ishlata oladi. Kanallar bu ro'yxatda yo'q. Shuning
uchun jonli bonusga logotip qo'shishdan oldin aniqlash kerak: kanalda
logotip ko'rinadimi yoki oddiy emojiga aylanadimi.

Skript nima qiladi:
  1. Emoji to'plamini o'qiydi (getStickerSet) va har birining ID sini
     taxminiy klub bilan birga logga chiqaradi;
  2. Adminga barcha logotiplar bilan sinov xabarini yuboradi;
  3. `--channel` berilsa, kanalga ham OVOZSIZ yuboradi, Telegram qaytargan
     xabarda nechta logotip saqlanganini sanaydi va xabarni 60 soniyadan
     keyin o'chiradi.

Ishlatish:
    python -m scripts.emoji_test            # faqat admin
    python -m scripts.emoji_test --channel  # admin + kanal (60 soniya)
"""
from __future__ import annotations

import argparse
import html
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot import config, telegram  # noqa: E402

SET_NAME = "FPLUzbekistan_by_FPLUzbekistan_bot"
FALLBACK = "⚽"
# To'plamdagi tartib (rasmda ko'ringanidek): klublar alifbo bo'yicha, oxirida
# Premier League va FPLUzbekistan belgisi. Logdagi jadval bilan solishtirib,
# to'g'riligini ko'z bilan tekshirish kerak.
ASSUMED_ORDER = ("ARS", "AVL", "BOU", "BRE", "BHA", "CHE", "COV", "CRY", "EVE", "FUL",
                 "HUL", "IPS", "LEE", "LIV", "MCI", "MUN", "NEW", "NFO", "TOT", "SUN",
                 "PL", "FPLUZ")


def tg_emoji(emoji_id: str, fallback: str = FALLBACK) -> str:
    return f'<tg-emoji emoji-id="{html.escape(emoji_id)}">{fallback}</tg-emoji>'


def kept(message: dict) -> int:
    """Telegram qaytargan xabarda nechta custom emoji saqlangan."""
    return sum(1 for e in (message.get("entities") or []) if e.get("type") == "custom_emoji")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", action="store_true", help="kanalga ham ovozsiz yuborish")
    ap.add_argument("--set", default=SET_NAME)
    args = ap.parse_args()

    pack = telegram._call("getStickerSet", name=args.set)
    stickers = pack.get("stickers") or []
    print(f"To'plam: {pack.get('title')} ({args.set}) — {len(stickers)} ta emoji\n")
    rows = []
    for i, s in enumerate(stickers):
        club = ASSUMED_ORDER[i] if i < len(ASSUMED_ORDER) else "?"
        rows.append((club, s.get("custom_emoji_id"), s.get("emoji") or FALLBACK))
        print(f"  {i + 1:>2}. {club:<6} {s.get('custom_emoji_id')}  {s.get('emoji')}")
    if not rows:
        print("::error::To'plam bo'sh yoki topilmadi.")
        return 1

    lines = ["<b>Klub logotiplari — sinov</b>", ""]
    for club, emoji_id, fallback in rows:
        lines.append(f"{tg_emoji(emoji_id, fallback)} {club}")
    lines += ["", f"{tg_emoji(rows[4][1])} BRE 1:1 MCI {tg_emoji(rows[14][1])}"]
    text = "\n".join(lines)
    total = len(rows) + 2

    admin = config.ADMIN_CHAT_ID
    if admin:
        msg = telegram._call("sendMessage", chat_id=admin, text=text, parse_mode="HTML")
        print(f"\nAdmin chat: {kept(msg)}/{total} logotip saqlandi")

    if args.channel:
        try:
            msg = telegram._call("sendMessage", chat_id=config.CHANNEL_ID, text=text,
                                 parse_mode="HTML", disable_notification=True)
        except telegram.TelegramError as exc:
            print(f"::error::Kanalga yuborib bo'lmadi: {exc}")
            return 1
        n = kept(msg)
        print(f"Kanal:      {n}/{total} logotip saqlandi")
        if n == total:
            print("::notice::Kanal logotiplarni QABUL QILADI — jonli bonusga qo'shsa bo'ladi.")
        elif n == 0:
            print("::warning::Kanal logotiplarni oddiy emojiga aylantirdi — "
                  "Telegram botlarga kanalda custom emoji'ga ruxsat bermayapti.")
        else:
            print(f"::warning::Kanal logotiplarning faqat bir qismini saqladi ({n}/{total}).")
        time.sleep(60)
        try:
            telegram._call("deleteMessage", chat_id=config.CHANNEL_ID,
                           message_id=msg.get("message_id"))
            print("Sinov xabari kanaldan o'chirildi.")
        except telegram.TelegramError as exc:
            print(f"::warning::Sinov xabarini o'chirib bo'lmadi — qo'lda o'chiring: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

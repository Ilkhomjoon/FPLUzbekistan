"""“The Battle x FPLUzbekistan” — kanallar va jamoalar ekspertlarga qarshi.

Liga (503479) mavsum boshida ochilgan: boshqa kanallar, guruhlar va
do'stlar birgalashib jamoa tuzib, FPLUzbekistan ekspertlari jamoasi bilan
bahslashadi. Har tur yakunida alohida post chiqadi:

  · tur g'olibi;
  · ekspertlar natijasi va bu tur ulardan nechta jamoa ko'p olgani;
  · to'liq jadval — har bir qatnashchi o'zini topadi;
  · oy peshqadami — jadvalda ancha orqada qolganlar uchun ham har oy yangi
    imkoniyat.

Jamoa nomlari ularning kanaliga havola bo'ladi (BATTLE_LINKS). Shu sabab
qatnashchilar postni o'z kanalida ulashishga qiziqadi.

Vaqt
----
Tur sharhi chiqqandan keyin (gw_review.json): eng erta BATTLE_POST_AT da
va sharhdan kamida BATTLE_GAP daqiqa o'tgach. Kech bo'lib qolsa —
ertasiga. Keyingi tur deadline'i o'tib ketgan bo'lsa (jadval yangi turning
jonli ochkolarini ko'rsata boshlaydi) — o'tkazib yuboriladi.
"""
from __future__ import annotations

import argparse
import html
import logging
import sys
from datetime import datetime, timedelta, timezone

from . import config, fpl_api, storage, telegram, waiter
from .formatting import esc, num
from .gw_review import Manager, standings_rows

log = logging.getLogger("battle")

MONTHS_UZ = {
    "January": "Yanvar", "February": "Fevral", "March": "Mart", "April": "Aprel",
    "May": "May", "June": "Iyun", "July": "Iyul", "August": "Avgust",
    "September": "Sentabr", "October": "Oktabr", "November": "Noyabr",
    "December": "Dekabr",
}


# ---------------- ma'lumot ----------------

def links() -> dict[int, str]:
    """entry -> havola. Ekspertlar jamoasi doim kanalimizga bog'lanadi."""
    out: dict[int, str] = {}
    for part in (config.BATTLE_LINKS or "").split(","):
        entry, _, url = part.strip().partition("=")
        if entry.strip().isdigit() and url.strip():
            out[int(entry)] = url.strip()
    out.setdefault(config.BATTLE_SELF,
                   "https://t.me/" + config.CHANNEL_TAG.lstrip("@"))
    return out


def month_leader(bootstrap: dict, gw: int, league: int) -> tuple[str, Manager] | None:
    """Joriy oy (FPL `phases`) bo'yicha birinchi o'rindagi jamoa."""
    phase = next((p for p in bootstrap.get("phases", [])
                  if p.get("id") != 1
                  and (p.get("start_event") or 0) <= gw <= (p.get("stop_event") or 0)), None)
    if not phase:
        return None
    try:
        _, rows = standings_rows(league, phase=phase["id"])
    except Exception as exc:
        log.warning("Oylik jadval olinmadi: %s", exc)
        return None
    if not rows:
        return None
    top = min(rows, key=lambda m: (m.rank or 10**9, -m.total))
    return MONTHS_UZ.get(phase.get("name", ""), phase.get("name", "")), top


# ---------------- matn ----------------

def team_link(m: Manager, hrefs: dict[int, str]) -> str:
    url = hrefs.get(m.entry)
    name = esc(m.team)
    return f'<a href="{html.escape(url, quote=True)}">{name}</a>' if url else name


def move(m: Manager) -> str:
    """O'rin o'zgarishi: ▲2 / ▼1 / bo'sh."""
    if not m.last_rank or not m.rank or m.last_rank == m.rank:
        return ""
    diff = m.last_rank - m.rank
    return f"▲{diff}" if diff > 0 else f"▼{-diff}"


def battle_post(gw: int, rows: list[Manager], self_entry: int, hrefs: dict[int, str],
                month: tuple[str, Manager] | None = None) -> str:
    rows = sorted(rows, key=lambda m: m.rank or 10**9)
    lines = [f"⚔️ <b>The Battle x FPLUzbekistan · GW{gw}</b>",
             "Kanallar va jamoalar FPLUzbekistan ekspertlariga qarshi", ""]

    best = max(m.event_total for m in rows)
    winners = [m for m in rows if m.event_total == best]
    lines.append(f"🔥 Tur g'olibi: {', '.join(team_link(m, hrefs) for m in winners)} "
                 f"— {best} ochko")

    me = next((m for m in rows if m.entry == self_entry), None)
    if me:
        moved = move(me)
        lines.append(f"🎓 Ekspertlar: {me.event_total} ochko · {me.rank}-o'rin"
                     + (f" ({moved})" if moved else ""))
        others = [m for m in rows if m.entry != self_entry]
        beat = sum(1 for m in others if m.event_total > me.event_total)
        if beat == 0:
            lines.append("💪 Bu turda hech bir jamoa ekspertlardan ko'proq ochko to'play olmadi")
        else:
            lines.append(f"💪 Bu turda {len(others)} jamoadan {beat} tasi "
                         "ekspertlardan ko'proq ochko to'pladi")

    lines.append("")
    for m in rows:
        mark = "🎓 " if m.entry == self_entry else ""
        moved = move(m)
        lines.append(f"{m.rank}. {mark}{team_link(m, hrefs)} — {num(m.total)} "
                     f"(+{m.event_total})" + (f" {moved}" if moved else ""))

    if month:
        name, top = month
        lines += ["", f"📅 {esc(name)} peshqadami: {team_link(top, hrefs)} — "
                      f"{num(top.total)} ochko"]

    lines += ["", config.tags(config.BATTLE_HASHTAG), "", config.footer()]
    return "\n".join(lines)


# ---------------- vaqt ----------------

def post_moment(reviewed_at: datetime, now: datetime) -> datetime:
    """Eng erta BATTLE_POST_AT, va tur sharhidan kamida BATTLE_GAP daqiqa keyin."""
    slot = waiter.local_time_today(config.BATTLE_POST_AT, base=now)
    return max(slot, reviewed_at + timedelta(minutes=config.BATTLE_GAP))


# ---------------- asosiy ----------------

def run(force: bool = False) -> int:
    config.require_telegram()

    review = storage.load(config.GW_REVIEW_STATE_FILE, {}) or {}
    gw = review.get("event")
    if not gw or not review.get("posted_at"):
        log.info("Tur sharhi hali chiqmagan — Battle posti kutadi.")
        return 0

    state = storage.load(config.BATTLE_STATE_FILE, {}) or {}
    if state.get("event") == gw and not force:
        log.info("GW%d Battle posti allaqachon chiqarilgan.", gw)
        return 0

    bootstrap = fpl_api.get_bootstrap()
    current = next((e for e in bootstrap.get("events", []) if e.get("is_current")), None)
    if not force and current and current.get("id") != gw:
        # Keyingi tur boshlangan: jadval endi yangi turning jonli ochkolarini
        # ko'rsatadi — o'tgan tur haqidagi post noto'g'ri raqam beradi.
        log.warning("GW%d boshlanib bo'lgan — GW%d Battle posti o'tkazib yuborildi.",
                    current.get("id"), gw)
        storage.save(config.BATTLE_STATE_FILE, {"event": gw, "skipped": True})
        return 0

    if not force:
        now = waiter.now_utc()
        reviewed = datetime.fromisoformat(review["posted_at"])
        moment = post_moment(reviewed, now)
        if now < moment:
            minutes = (moment - now).total_seconds() / 60
            if minutes > config.BATTLE_MAX_MINUTES:
                log.info("Post vaqti (%s) hali uzoq — %.1f soat.", moment.isoformat(),
                         minutes / 60)
                return 0
            waiter.sleep_until(moment, label="The Battle",
                               budget_end=waiter.budget(config.BATTLE_MAX_MINUTES))
        elif now > waiter.local_time_today(config.BATTLE_LATEST, base=now):
            log.info("Kech bo'ldi (%s dan keyin) — post ertaga chiqadi.", config.BATTLE_LATEST)
            return 0

    name, rows = standings_rows(config.BATTLE_LEAGUE)
    if not rows:
        log.error("Liga %s bo'sh yoki o'qilmadi — post chiqmadi.", config.BATTLE_LEAGUE)
        return 1
    month = month_leader(bootstrap, gw, config.BATTLE_LEAGUE)
    text = battle_post(gw, rows, config.BATTLE_SELF, links(), month)

    record = {"event": gw,
              "posted_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        res = telegram.send_message(text)
        record["message_id"] = res.get("message_id")
    except telegram.TelegramUncertain as exc:
        # Javob kelmadi — post chiqqan bo'lishi mumkin. Holatni baribir yozamiz,
        # aks holda keyingi cron takror nusxa chiqaradi.
        record["uncertain"] = True
        storage.save(config.BATTLE_STATE_FILE, record)
        log.error("GW%d Battle posti: %s", gw, exc)
        telegram.notify_admin(
            f"⚠️ <b>The Battle</b>\nGW{gw} posti yuborildi, lekin Telegramdan javob "
            "kelmadi. Kanalni tekshir: chiqmagan bo'lsa — battle.yml ni "
            "<code>force</code> bilan ishga tushir."
        )
        return 1

    storage.save(config.BATTLE_STATE_FILE, record)
    log.info("GW%d Battle posti yuborildi (%s, %d jamoa)", gw, name, len(rows))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="The Battle x FPLUzbekistan — tur posti")
    ap.add_argument("--dry-run", action="store_true", help="Telegramga yubormaydi")
    ap.add_argument("--force", action="store_true", help="Vaqt tekshiruvisiz, hoziroq")
    args = ap.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    if args.dry_run:
        config.DRY_RUN = True
    try:
        return run(force=args.force)
    except Exception as exc:
        log.exception("Battle skriptida xatolik")
        telegram.notify_admin(f"⚠️ <b>FPL bot (The Battle)</b>\n<code>{telegram.esc(repr(exc))}</code>")
        return 1


if __name__ == "__main__":
    sys.exit(main())

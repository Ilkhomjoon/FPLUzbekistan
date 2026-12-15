"""Sozlamalar — hammasi environment variable (.env yoki GitHub Secrets) orqali."""
from __future__ import annotations

import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = Path(os.getenv("ENV_FILE", ROOT / ".env"))

# .env ni yuklash. Nima bo'lganini DOTENV_STATUS da saqlaymiz — jimgina
# o'tib ketmaslik uchun (avval shu sabab "sozlama yo'q" xatosi tushunarsiz edi).
DOTENV_STATUS = ""
try:
    from dotenv import load_dotenv

    if ENV_FILE.is_file():
        load_dotenv(ENV_FILE, override=False)
        DOTENV_STATUS = f"OK — {ENV_FILE}"
    elif load_dotenv(override=False):
        DOTENV_STATUS = "OK — joriy papkadagi .env"
    else:
        DOTENV_STATUS = f"XATO — .env fayl topilmadi ({ENV_FILE})"
except ImportError:
    DOTENV_STATUS = "XATO — python-dotenv o'rnatilmagan: pip install python-dotenv"
except Exception as _exc:  # pragma: no cover
    DOTENV_STATUS = f"XATO — .env o'qilmadi: {_exc}"


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on", "ha"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, "").strip() or default)
    except ValueError:
        return default


def _float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, "").strip() or default)
    except ValueError:
        return default


DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))

# --- Telegram ---
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "").strip()  # @FPLUzbekistan yoki -100...
ADMIN_CHAT_ID = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()  # xatolik xabarlari uchun

# --- Umumiy ---
# Telegram javobini shuncha soniya kutamiz. 60 kamlik qilgan edi:
# 14-noyabrda narx bashorati posti aynan shu chegarada yiqildi.
TELEGRAM_TIMEOUT = _int("TELEGRAM_TIMEOUT", 120)
ERROR_ALERT_AFTER = _int("ERROR_ALERT_AFTER", 3)  # necha marta ketma-ket xatodan keyin xabar berilsin
DRY_RUN = _bool("DRY_RUN", False)          # True bo'lsa Telegramga yubormaydi, terminalga chiqaradi
CHANNEL_TAG = os.getenv("CHANNEL_TAG", "@FPLUzbekistan")
# Kanal nomidan oldin turadigan iqtibos — botimiz reklamasi. Bo'sh qilib
# qo'yilsa, postlar avvalgidek faqat kanal nomi bilan tugaydi.
BOT_PROMO = os.getenv("BOT_PROMO", "@FPLUzbekistan_bot — Sizning tahlillaringizga ko'makchi")
# Har bir postning oxirida turadigan umumiy hashtag. Telegram qidiruvi
# hashtaglar bo'yicha ishlaydi: "#PriceChanges" ni faqat FPL biladigan odam
# qidiradi, "#FPL" ni esa o'yinni endi boshlagan ham. Yangi obunachi aynan
# shu keng so'z orqali keladi.
COMMON_HASHTAG = os.getenv("COMMON_HASHTAG", "#FPL")


def tags(*names: str) -> str:
    """Postning hashtaglari: o'ziga xosi, keyin umumiy #FPL.

    Takrorlanmaydi — COMMON_HASHTAG allaqachon ro'yxatda bo'lsa yoki
    bitta sozlamada bir nechta hashtag yozilgan bo'lsa ham.
    """
    out: list[str] = []
    for name in (*names, COMMON_HASHTAG):
        for tag in str(name or "").split():
            if tag and tag not in out:
                out.append(tag)
    return " ".join(out)
LOCAL_TZ = os.getenv("LOCAL_TZ", "Asia/Tashkent")        # vaqtlarni ko'rsatish uchun
MATCHDAY_TZ = os.getenv("MATCHDAY_TZ", "Europe/London")  # "o'yin kuni" shu zona bo'yicha aniqlanadi


def footer() -> str:
    """Har bir postning eng oxiri: bot reklamasi (iqtibos), bo'sh qator, kanal nomi.

    Hashtaglar bilan orasidagi bo'sh qatorni chaqiruvchi o'zi qo'yadi —
    ya'ni post shunday tugaydi:

        #PriceChanges #FPL
        (bo'sh qator)
        ┃ @FPLUzbekistan_bot — Sizning tahlillaringizga ko'makchi
        (bo'sh qator)
        @FPLUzbekistan
    """
    if not BOT_PROMO:
        return CHANNEL_TAG
    return f"<blockquote>{html.escape(BOT_PROMO, quote=False)}</blockquote>\n\n{CHANNEL_TAG}"


# --- Narx o'zgarishlari ---
PRICE_STATE_FILE = DATA_DIR / "prices.json"
PRICE_HASHTAG = os.getenv("PRICE_HASHTAG", "#PriceChanges")
PRICE_SHOW_TEAM = _bool("PRICE_SHOW_TEAM", False)  # "Cherki (MCI) (£6.5M)" ko'rinishi
# --watch rejimi: cron erta uyg'onadi, o'zgarishni kutadi va aynan PRICE_POST_AT
# da yuboradi. Shu tufayli GitHub cron'i 1 soat kechiksa ham post o'z vaqtida chiqadi.
PRICE_POST_AT = os.getenv("PRICE_POST_AT", "06:00")        # LOCAL_TZ bo'yicha
PRICE_WATCH_UNTIL = os.getenv("PRICE_WATCH_UNTIL", "07:30")  # shu vaqtgacha kutamiz
PRICE_POLL = _int("PRICE_POLL", 120)                       # necha soniyada bir tekshirilsin
PRICE_MAX_MINUTES = _int("PRICE_MAX_MINUTES", 300)         # jarayon maksimal necha daqiqa yashaydi

# --- Live bonus ---
LIVE_STATE_FILE = DATA_DIR / "live_message.json"
LIVE_HASHTAG = os.getenv("LIVE_HASHTAG", "#BonusPoints")
LIVE_LABEL = os.getenv("LIVE_LABEL", "🔴 LIVE")      # o'yin ketayotgandagi sarlavha belgisi
DONE_LABEL = os.getenv("DONE_LABEL", "✅ YAKUNLANDI")  # hammasi tugagandagi belgi
WAIT_LABEL = os.getenv("WAIT_LABEL", "⚪️ KUTILMOQDA")  # hali boshlanmagan
# O'yin daqiqasi hisob yonida chiqsinmi: "Spurs 0:0 Aston Villa · 37'"
SHOW_CLOCK = _bool("SHOW_CLOCK", True)
HALFTIME_LABEL = os.getenv("HALFTIME_LABEL", "Tanaffus")   # birinchi bo'lim tugagach
HALFTIME_EMOJI = os.getenv("HALFTIME_EMOJI", "🟡")          # tanaffusda qizil emas, sariq
FULLTIME_MINUTE = _int("FULLTIME_MINUTE", 90)              # shundan keyin "90+" yoziladi
SHOW_BPS = _bool("SHOW_BPS", True)                   # bonus yonida BPS ham ko'rsatilsinmi
# Xabar oxirida, hashtagdan oldin chiqadigan qisqa izoh — "BPS nima?" degan
# savol juda ko'p kelgani uchun. Bo'sh qilib qo'yilsa umuman chiqmaydi.
BPS_NOTE = os.getenv(
    "BPS_NOTE",
    "BPS — bonus ochkolarini hisoblash tizimi. Eng yuqori BPS "
    "ko'rsatkichiga ega futbolchilar bonus ochkolarini oladi.",
)
SHOW_DEFCON = _bool("SHOW_DEFCON", True)             # DefCon oluvchilar qatori chiqsinmi
SHOW_GOALS = _bool("SHOW_GOALS", True)               # gol va assistlar qatori chiqsinmi
SHOW_CARDS = _bool("SHOW_CARDS", True)               # sariq/qizil kartochkalar chiqsinmi
GOALS_SHOW_TEAM = _bool("GOALS_SHOW_TEAM", False)    # "Saka (ARS, 1)" ko'rinishi
BONUS_MIN_BPS = _int("BONUS_MIN_BPS", 5)             # shundan past BPS hisobga olinmaydi
                                                     # (o'yinga chiqqani uchun 3, 60-daqiqadan keyin 6 beriladi)
BONUS_MAX_PLAYERS = _int("BONUS_MAX_PLAYERS", 6)     # bitta o'yinda ko'pi bilan nechta qator
DEFCON_TTL = _int("DEFCON_TTL", 120)                 # DefCon ma'lumoti necha soniyada bir yangilanadi
LIVE_INTERVAL = _int("LIVE_INTERVAL", 60)            # necha soniyada bir yangilanadi
LIVE_MAX_MINUTES = _int("LIVE_MAX_MINUTES", 300)     # bitta jarayon maksimal necha daqiqa ishlaydi
LIVE_START_LEAD = _int("LIVE_START_LEAD", 5)         # o'yin boshlanishiga necha daqiqa qolganda uyg'onsin
LIVE_PREKICK_POLL = _int("LIVE_PREKICK_POLL", 60)    # o'yingacha shuncha soniya qolganda
                                                     # tez-tez so'ray boshlaymiz (undan oldin uxlaymiz)
LIVE_FINISH_GRACE = _int("LIVE_FINISH_GRACE", 10)    # oxirgi o'yin tugagach yana necha daqiqa kuzatsin
# Gol soni kamaygan javob (VAR) shuncha marta ketma-ket kelsa qabul qilinadi.
# LIVE_INTERVAL=60 da bu ~3 daqiqa: eski CDN nusxasi o'tib ketadi, VAR esa qoladi.
LIVE_GOAL_DROP_CONFIRM = _int("LIVE_GOAL_DROP_CONFIRM", 3)
COLLAPSE_FINISHED = _bool("COLLAPSE_FINISHED", True)  # tugagan o'yinlar yig'ilgan holda tursinmi
PIN_LIVE_MESSAGE = _bool("PIN_LIVE_MESSAGE", True)   # jonli xabar kanal tepasiga qadalsinmi
UNPIN_AFTER_FINAL = _bool("UNPIN_AFTER_FINAL", True) # yakuniy yangilanishdan keyin olinsinmi
LIVE_ACTIVE_AFTER = _int("LIVE_ACTIVE_AFTER", 12)    # oxirgi o'yin tugagach yana necha soat
                                                     # davomida workflow ishga tushsin (soat)
FINAL_SWEEP_MINUTES = _int("FINAL_SWEEP_MINUTES", 150)  # kun yakunlangach necha daqiqadan so'ng
                                                     # oxirgi marta yangilansin (rasmiy DefCon uchun)


# --- Narx bashorati (kechqurungi post) ---
PRICE_WATCH_STATE_FILE = DATA_DIR / "price_watch.json"
PRICE_WATCH_HASHTAG = os.getenv("PRICE_WATCH_HASHTAG", "#PriceWatch")
PRICE_WATCH_MIN = _int("PRICE_WATCH_MIN", 85)          # shu foizdan pastlari ro'yxatga tushmaydi
PRICE_WATCH_MAX = _int("PRICE_WATCH_MAX", 8)           # har tomonda ko'pi bilan nechta futbolchi
PRICE_WATCH_SURE = _int("PRICE_WATCH_SURE", 100)       # shundan oshgani "kutilmoqda" deb qalin yoziladi
PRICE_WATCH_MAX_MINUTES = _int("PRICE_WATCH_MAX_MINUTES", 300)  # jarayon maksimal ish vaqti
# Takror postga qarshi: bitta post bitta "kecha"ga tegishli. Kecha yarim tunda
# emas, shu vaqtda tugaydi — 23:00 dagi post va uning tongi 03:30 gacha bo'lgan
# yangilanishlari bitta kechada qoladi, ertasi kechqurun esa yangisi chiqadi.
PRICE_WATCH_NIGHT_ENDS = os.getenv("PRICE_WATCH_NIGHT_ENDS", "12:00")
# Post chiqqandan keyin xuddi shu xabar shu vaqtgacha yangilanib turadi —
# bashorat foizlari tun davomida o'zgaradi.
PRICE_WATCH_UPDATE_UNTIL = os.getenv("PRICE_WATCH_UPDATE_UNTIL", "03:30")
PRICE_WATCH_INTERVAL = _int("PRICE_WATCH_INTERVAL", 3600)   # yangilanishlar orasi, soniya
# FPL post vaqtida rad etsa (403/5xx): shuncha daqiqa davomida, har
# PRICE_WATCH_RETRY soniyada qayta so'raymiz
PRICE_WATCH_RETRY = _int("PRICE_WATCH_RETRY", 180)
PRICE_WATCH_RETRY_FOR = _int("PRICE_WATCH_RETRY_FOR", 60)
# Birinchi postdan keyin ro'yxatga qo'shilganlar shu belgi bilan ajratiladi
PRICE_WATCH_NEW_MARK = os.getenv("PRICE_WATCH_NEW_MARK", "🆕")

# --- Jamoa yangiliklari (jarohat, diskvalifikatsiya, tuzalish) ---
NEWS_STATE_FILE = DATA_DIR / "team_news.json"
NEWS_HASHTAG = os.getenv("NEWS_HASHTAG", "#TeamNews")
NEWS_MIN_OWNED = _float("NEWS_MIN_OWNED", 3.0)   # egaligi shundan past bo'lsa kuzatilmaydi
NEWS_MAX_ROWS = _int("NEWS_MAX_ROWS", 12)        # bitta postdagi maksimal qator
# Oddiy kunlarda shu oynada bitta tekshiruv. Toshkent 14:00 = Londonda 09:00,
# ya'ni FPL xodimlari ish boshlaydi; 23:00 da esa u yerda kech bo'ladi.
NEWS_WINDOW = os.getenv("NEWS_WINDOW", "14:00-23:00")
# Deadline'gacha shuncha daqiqa qolganda jarayon yashab qoladi va tez-tez
# tekshiradi — o'sha payt har daqiqa qimmat.
NEWS_RUSH_LEAD = _int("NEWS_RUSH_LEAD", 360)
# CDN turli yoshdagi nusxalarni qaytaradi: bitta javobga ishonib bo'lmaydi.
# O'zgarish shuncha marta KETMA-KET bir xil ko'rinsagina e'lon qilinadi.
NEWS_CONFIRM = _int("NEWS_CONFIRM", 2)
# Tasdiq talab qilingani uchun oraliq qisqartirildi: 2 x 300 s = 5 daqiqa
# kechikish, avvalgi 600 s da esa 10 daqiqa bo'lardi.
NEWS_INTERVAL = _int("NEWS_INTERVAL", 300)       # intensiv rejimdagi tekshiruv oralig'i
NEWS_MAX_MINUTES = _int("NEWS_MAX_MINUTES", 300)  # jarayon maksimal ish vaqti
# Kanaldagi oxirgi postdan (har qanday — botniki ham, qo'lda chiqarilgani ham)
# kamida shuncha daqiqa o'tgandan keyingina yangilik chiqadi: muhim post
# darhol ostida qolib ketmasin. 0 — qoida o'chiq.
NEWS_POST_GAP = _int("NEWS_POST_GAP", 60)
# Deadline'ga shuncha daqiqadan kam qolganda oraliq qoidasi ishlamaydi:
# o'sha paytdagi jarohat xabari kechiksa, foydasi qolmaydi.
NEWS_GAP_FREE_LEAD = _int("NEWS_GAP_FREE_LEAD", 60)

# --- Deadline statistikasi (sardorlar va chiplar) ---
STATS_STATE_FILE = DATA_DIR / "deadline_stats.json"
STATS_HASHTAG = os.getenv("STATS_HASHTAG", "#GWStats")
STATS_LEAD = _int("STATS_LEAD", 40)          # birinchi o'yingacha shuncha daqiqa qolganda boshlanadi
STATS_MIN_LEAD = _int("STATS_MIN_LEAD", 3)   # bundan kam qolgan bo'lsa umuman chiqarmaymiz
STATS_WAKE_LEAD = _int("STATS_WAKE_LEAD", 300)  # --wait rejimida: o'yingacha shuncha daqiqadan
STATS_MAX_MINUTES = _int("STATS_MAX_MINUTES", 300)  # jarayon maksimal ish vaqti
                                             # kam qolgan bo'lsa jarayon chiqmaydi, kutib turadi
STATS_WORKERS = _int("STATS_WORKERS", 6)     # parallel so'rovlar soni (FPL API'ni bo'g'ib qo'ymaslik uchun)
STATS_MAX_ENTRIES = _int("STATS_MAX_ENTRIES", 20000)  # xavfsizlik chegarasi
STATS_TOP_N = _int("STATS_TOP_N", 5)         # nechta sardor ko'rsatilsin


# --- Tur yakunlari sharhi ---
GW_REVIEW_STATE_FILE = DATA_DIR / "gw_review.json"
GW_REVIEW_HASHTAG = os.getenv("GW_REVIEW_HASHTAG", "#GWReview")
GW_REVIEW_TOP_N = _int("GW_REVIEW_TOP_N", 5)   # har ligada nechta menejer ko'rsatilsin
# 2026/27 dan FPL ochkolarni turning oxirgi o'yinidan keyingi kuni Britaniya
# vaqti bilan 09:00 da yakuniy qiladi. Toshkentda bu yozda 13:00, qishda 14:00 —
# shuning uchun aniq soat emas, kuzatuv ishlatiladi.
GW_REVIEW_UNTIL = os.getenv("GW_REVIEW_UNTIL", "22:00")  # shu vaqtgacha kutamiz
GW_REVIEW_POLL = _int("GW_REVIEW_POLL", 180)             # necha soniyada bir tekshiriladi
# FPL API CDN orqali beriladi: turli serverlar turli yoshdagi nusxani qaytaradi.
# Bitta eski javob "tayyor" deb ko'rsatib qo'ymasligi uchun ketma-ket tasdiq talab qilamiz.
GW_REVIEW_CONFIRM = _int("GW_REVIEW_CONFIRM", 2)         # necha marta ketma-ket tasdiqlansin
GW_REVIEW_CONFIRM_WAIT = _int("GW_REVIEW_CONFIRM_WAIT", 30)  # tasdiqlar orasidagi tanaffus
GW_REVIEW_MAX_MINUTES = _int("GW_REVIEW_MAX_MINUTES", 300)   # jarayon maksimal ish vaqti
# FPL "leagues: Updating" bayrog'i osilib qolishi mumkin (19-oktyabrda ikki kun
# turdi). Ochkolar yakuniy bo'lgandan keyin shuncha daqiqa kutamiz, keyin bu
# bayroqqa qaramaymiz — jadval tayyorligini liganing o'z ma'lumotidan bilamiz.
LEAGUE_UPDATE_GRACE = _int("LEAGUE_UPDATE_GRACE", 120)


# --- Differentiallar (tur oralig'idagi post) ---
DIFF_STATE_FILE = DATA_DIR / "differentials.json"
DIFF_HASHTAG = os.getenv("DIFF_HASHTAG", "#Differentials")
DIFF_POST_AT = os.getenv("DIFF_POST_AT", "20:00")     # LOCAL_TZ bo'yicha
DIFF_LATEST = os.getenv("DIFF_LATEST", "23:00")       # bundan kech bo'lsa ertaga chiqadi
DIFF_MAX_OWN = _float("DIFF_MAX_OWN", 10.0)           # "differential" chegarasi, %
DIFF_MIN_POINTS = _int("DIFF_MIN_POINTS", 7)          # o'tgan turda shundan kam olgani chiqmaydi
DIFF_TOP_N = _int("DIFF_TOP_N", 5)                    # har bo'limda nechta qator
# 👑 bo'limi. Ro'yxat yetarli chiqmasa keyingi bosqichga o'tiladi: avval top-100,
# kerak bo'lsa top-1000. Kam bo'lsa ham mayli — asosiysi ochko keltirgani chiqsin.
DIFF_ELITE_TIERS = os.getenv("DIFF_ELITE_TIERS", "100,1000")
DIFF_TOP100_MIN = _float("DIFF_TOP100_MIN", 12.0)     # top ro'yxatda shundan ko'p bo'lsa qiziq
# 👑 bo'limi bitta turga emas, oxirgi bir necha turga qaraydi: bitta omadli
# tur ("12 ochko oldi, keyingi 4 turda jim") ro'yxatga tushib qolmasin.
DIFF_RECENT_GWS = _int("DIFF_RECENT_GWS", 5)               # necha turlik oyna
DIFF_RECENT_MIN = _int("DIFF_RECENT_MIN", 25)              # shu oynadagi jami ochko chegarasi
DIFF_RECENT_HAUL = _int("DIFF_RECENT_HAUL", 5)             # "yaxshi tur" shundan boshlanadi
DIFF_RECENT_WEEKS = _int("DIFF_RECENT_WEEKS", 2)           # kamida nechta "yaxshi tur" bo'lsin
DIFF_ELITE_MIN_ROWS = _int("DIFF_ELITE_MIN_ROWS", 3)       # shundan kam bo'lsa ro'yxat kengayadi
DIFF_RISING_N = _int("DIFF_RISING_N", 3)              # "kech qolmang" bo'limidagi qatorlar
DIFF_FIXTURES = _int("DIFF_FIXTURES", 3)              # kalendar necha turni ko'rsatsin
DIFF_CALENDAR_N = _int("DIFF_CALENDAR_N", 3)          # nechta futbolchi uchun kalendar
DIFF_LOCAL_LEAGUE = _bool("DIFF_LOCAL_LEAGUE", True)  # "bizning ligada" bo'limi chiqsinmi
DIFF_POLL = _bool("DIFF_POLL", True)                  # so'rovnoma yuborilsinmi
DIFF_POLL_OPTIONS = _int("DIFF_POLL_OPTIONS", 3)      # so'rovnomadagi futbolchilar soni
# Bir turda bir nechta transfer qilinadi — bitta javob bilan cheklamaymiz
DIFF_POLL_MULTI = _bool("DIFF_POLL_MULTI", True)
DIFF_WORKERS = _int("DIFF_WORKERS", 6)                # parallel so'rovlar
DIFF_MAX_MINUTES = _int("DIFF_MAX_MINUTES", 300)      # jarayon maksimal ish vaqti

# Top-1000 egalik tarixi. 👑 bo'limi uchun tarkiblar allaqachon o'qilgan —
# ularni tashlab yubormasdan yozib qo'yamiz. Shu tarix bo'lgani uchun keyinchalik
# "falonchi top-1000 da necha hafta ichida qanchaga ko'tarildi" degan chart
# chiqarish mumkin bo'ladi. Tarixsiz esa o'tmishni qayta tiklash imkoni yo'q:
# FPL eski turlarning tarkiblarini qaytaradi, lekin 1000 ta so'rov har tur uchun.
# Kogorta: skanerlanadigan 1000 menejer ro'yxati bir marta olinadi va
# muzlatiladi — sabablari bot/elite_cohort.py da yozilgan.
ELITE_COHORT = _bool("ELITE_COHORT", True)
ELITE_COHORT_FILE = DATA_DIR / "elite_cohort.json"
ELITE_COHORT_MIN = _int("ELITE_COHORT_MIN", 500)   # shundan kam qolsa ro'yxat yangilanadi

ELITE_HISTORY = _bool("ELITE_HISTORY", True)
ELITE_HISTORY_FILE = DATA_DIR / "elite_history.json"
# Chegara past: "harakat" chartida futbolchining 3 tur oldingi egaligi kerak.
# Chegara 3% bo'lsa, o'sha paytda 2.9% da turgani faylga tushmaydi va chartda
# nol bo'lib ko'rinadi — ya'ni o'sish bo'rttirib ko'rsatiladi. 1% da bu xato
# ko'pi bilan 1 foiz bandi.
ELITE_HISTORY_MIN = _float("ELITE_HISTORY_MIN", 1.0)   # shundan past egalik yozilmaydi
ELITE_HISTORY_KEEP = _int("ELITE_HISTORY_KEEP", 15)    # oxirgi nechta tur saqlansin


# --- "Yetakchilar kimlarni olyapti" (top-1000 egaligidagi harakat) ---
MOVERS_STATE_FILE = DATA_DIR / "elite_movers.json"
MOVERS_HASHTAG = os.getenv("MOVERS_HASHTAG", "#TopMovers")
MOVERS_WINDOW = _int("MOVERS_WINDOW", 3)           # necha turlik o'zgarishga qaraymiz
MOVERS_MIN_EVENTS = _int("MOVERS_MIN_EVENTS", 3)   # tarixda shundan kam tur bo'lsa post yo'q
MOVERS_TOP_N = _int("MOVERS_TOP_N", 5)             # nechta futbolchi ko'rsatiladi
MOVERS_MIN_RISE = _float("MOVERS_MIN_RISE", 3.0)   # shundan kam o'sgani "harakat" emas, %
# Differentiallar 19:50 da uyg'onib tarixni yozadi. Bu post undan 10 daqiqa
# oldin uyg'onadi — ya'ni yangi turni ERTASI kuni ko'radi va chiqaradi.
# Shu tufayli ikkita post bir kechada to'planib qolmaydi.
MOVERS_POST_AT = os.getenv("MOVERS_POST_AT", "19:40")
MOVERS_LATEST = os.getenv("MOVERS_LATEST", "23:00")   # bundan kech bo'lsa ertaga
# 19:40 keyingi deadline'dan shuncha daqiqa oldin sig'masa — post o'sha kuni
# MOVERS_EARLY_AT da chiqadi (cron 10:50 da ham uyg'otadi)
MOVERS_EARLY_AT = os.getenv("MOVERS_EARLY_AT", "11:00")
MOVERS_DEADLINE_GAP = _int("MOVERS_DEADLINE_GAP", 180)
MOVERS_MAX_MINUTES = _int("MOVERS_MAX_MINUTES", 300)  # jarayon maksimal ish vaqti
# Kogorta yangilanganda yangi ro'yxat bo'yicha faqat bitta tur bo'lib qoladi.
# Chart uzilib qolmasligi uchun yetishmayotgan turlar o'sha zahoti to'ldiriladi
# (har biri ~1000 so'rov). Bu birinchi ishga tushirishda ham qo'l keladi.
MOVERS_BACKFILL = _bool("MOVERS_BACKFILL", True)
MOVERS_BACKFILL_MAX = _int("MOVERS_BACKFILL_MAX", 3)  # bitta jarayonda ko'pi bilan nechta tur



# --- The Battle x FPLUzbekistan (kanallar va jamoalar ekspertlarga qarshi) ---
BATTLE_STATE_FILE = DATA_DIR / "battle.json"
BATTLE_HASHTAG = os.getenv("BATTLE_HASHTAG", "#TheBattle")
BATTLE_LEAGUE = _int("BATTLE_LEAGUE", 503479)
BATTLE_SELF = _int("BATTLE_SELF", 715763)          # ekspertlar jamoasi (FPLUzbekistan)
# Jamoa nomlariga havola: "entry=havola,entry=havola". Bizning jamoa
# ko'rsatilmasa ham kanalimizga bog'lanadi.
BATTLE_LINKS = os.getenv("BATTLE_LINKS", "")
# Tur sharhidan keyin: eng erta shu soatda va sharhdan kamida BATTLE_GAP
# daqiqa o'tgach. BATTLE_LATEST dan kech bo'lsa — ertasiga.
BATTLE_POST_AT = os.getenv("BATTLE_POST_AT", "18:00")
BATTLE_GAP = _int("BATTLE_GAP", 60)
BATTLE_LATEST = os.getenv("BATTLE_LATEST", "23:00")
BATTLE_MAX_MINUTES = _int("BATTLE_MAX_MINUTES", 300)

# --- O'zbekiston poygasi (liga yetakchilari, rasm) ---
RACE_STATE_FILE = DATA_DIR / "race.json"
RACE_HASHTAG = os.getenv("RACE_HASHTAG", "#Poyga")
RACE_TOP_N = _int("RACE_TOP_N", 6)        # chartdagi menejerlar (ranglar soni bilan chegaralangan)
RACE_MIN_GW = _int("RACE_MIN_GW", 3)      # mavsum boshida poyga hali qiziq emas
RACE_WORKERS = _int("RACE_WORKERS", 6)    # parallel so'rovlar
# Jadvalda milliy liga o'rni ham ko'rsatiladi. 0 bo'lsa STATS_LEAGUES dagi
# IKKINCHI liga olinadi (birinchisi — bizning kanal ligasi).
RACE_NATIONAL_LEAGUE = _int("RACE_NATIONAL_LEAGUE", 0)
# Ochkolar rasman yakunlangandan shuncha soat o'tgach chiqadi. 48 soat —
# tur sharhi, differentiallar va harakat charti bilan to'qnashmasligi uchun.
RACE_LEAD = _int("RACE_LEAD", 48)
RACE_POST_AT = os.getenv("RACE_POST_AT", "20:00")
# O'rta hafta turi: odatiy vaqt keyingi deadline'dan keyin tushsa, post
# deadline'dan kamida shuncha daqiqa oldingi oxirgi RACE_EARLY_AT ga suriladi.
# 17:00 — harakat charti (19:40) va taqqoslash (20:30) dan oldin.
RACE_EARLY_AT = os.getenv("RACE_EARLY_AT", "17:00")
RACE_DEADLINE_GAP = _int("RACE_DEADLINE_GAP", 180)
RACE_GRACE = _int("RACE_GRACE", 150)          # shuncha kechiksa ham mayli
RACE_ALERT_WITHIN = _int("RACE_ALERT_WITHIN", 720)  # ogohlantirish oynasi
RACE_MAX_MINUTES = _int("RACE_MAX_MINUTES", 300)    # jarayon maksimal ish vaqti
# Ligaga qo'shilish kodi — postda ko'rsatiladi. Bo'sh bo'lsa qator chiqmaydi.
LEAGUE_CODE = os.getenv("LEAGUE_CODE", "").strip()

# --- Solishtirish charti (ikki futbolchi, rasm) ---
COMPARE_STATE_FILE = DATA_DIR / "compare.json"
COMPARE_HASHTAG = os.getenv("COMPARE_HASHTAG", "#Solishtirish")
CHART_DIR = Path(os.getenv("CHART_DIR", DATA_DIR / "charts"))
CHART_LOGO = Path(os.getenv("CHART_LOGO", ROOT / "assets" / "logo.png"))
# Post deadline'dan kamida COMPARE_LEAD daqiqa oldingi OXIRGI COMPARE_POST_AT da
# chiqadi: odamlar tarkibni kechqurun o'ylaydi, lekin deadline'ga 3 soat qolganda
# maslahat bergan ma'noli emas.
COMPARE_POST_AT = os.getenv("COMPARE_POST_AT", "20:30")
COMPARE_LEAD = _int("COMPARE_LEAD", 180)          # deadline'gacha eng kam zaxira, daqiqa
COMPARE_MIN_LEAD = _int("COMPARE_MIN_LEAD", 45)   # bundan kam qolsa umuman chiqmaydi
COMPARE_GRACE = _int("COMPARE_GRACE", 150)        # post vaqtidan shuncha kechiksa ham mayli
# Cron har kuni uyg'onadi, post esa haftada bir marta chiqadi — "vaqti kelmagan"
# holat odatiy. Ogohlantirish faqat post vaqti shu oynada bo'lsa yuboriladi.
COMPARE_ALERT_WITHIN = _int("COMPARE_ALERT_WITHIN", 720)
COMPARE_MAX_MINUTES = _int("COMPARE_MAX_MINUTES", 300)  # jarayon maksimal ish vaqti
COMPARE_MIN_GW = _int("COMPARE_MIN_GW", 3)        # mavsum boshida /90 raqamlari shovqinli
COMPARE_TREND_GWS = _int("COMPARE_TREND_GWS", 6)  # chizikdagi turlar soni
COMPARE_MIN_TRANSFERS = _int("COMPARE_MIN_TRANSFERS", 20000)  # juftlik uchun eng kam transfer
COMPARE_MIN_MINUTES = _int("COMPARE_MIN_MINUTES", 270)  # shkala: shuncha daqiqa o'ynaganlar
COMPARE_PIN = _bool("COMPARE_PIN", False)         # rasm kanal tepasiga qadalsinmi


def _leagues() -> list[tuple[int, str]]:
    """STATS_LEAGUES="137243:🏆 FPLUzbekistan,251:🇺🇿 Uzbekistan" ko'rinishida."""
    raw = os.getenv("STATS_LEAGUES", "137243:🏆 FPLUzbekistan,251:🇺🇿 Uzbekistan")
    out: list[tuple[int, str]] = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        league_id, _, label = part.partition(":")
        try:
            out.append((int(league_id), label.strip() or f"#{league_id}"))
        except ValueError:
            continue
    return out


STATS_LEAGUES = _leagues()

def require_telegram() -> None:
    """Telegram sozlamalari borligini tekshiradi (DRY_RUN da shart emas)."""
    if DRY_RUN:
        return
    missing = [n for n, v in (("TELEGRAM_BOT_TOKEN", BOT_TOKEN), ("TELEGRAM_CHANNEL_ID", CHANNEL_ID)) if not v]
    if missing:
        raise SystemExit(f"Sozlama yetishmayapti: {', '.join(missing)}. .env faylni yoki GitHub Secrets'ni tekshiring.")

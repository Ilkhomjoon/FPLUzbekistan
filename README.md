# FPLUzbekistan boti

[@FPLUzbekistan](https://t.me/FPLUzbekistan) kanali uchun avtomatlashtirilgan vazifalar:

1. **Narx o'zgarishlari** — har kuni ertalab futbolchilarning narxi tushgan/ko'tarilganini aniqlab, tayyor shablon bo'yicha post qiladi. O'zgarish bo'lmasa **hech narsa post qilinmaydi**, faqat logga yoziladi.
2. **Jamoa yangiliklari** — jarohat, diskvalifikatsiya va tuzalishlarni kuzatib, o'zgarganda darhol xabar beradi. FPL ning inglizcha izohi o'zbekchaga o'giriladi (`bot/news_uz.py` lug'ati). Deadline yaqin bo'lsa har 10 daqiqada tekshiradi.
3. **Jonli bonus ochkolar** — o'yin kuni birinchi o'yin boshlanishi bilan kanalga bitta xabar yuboradi va uni **har daqiqada** yangilab boradi (BPS asosidagi bonus, hisob, 🔴 → 🟢).
4. **Solishtirish charti** — deadline oldidan shu turda eng ko'p sotib olinayotgan ikki futbolchini radar chart qilib **rasm** sifatida chiqaradi. Juftlik bitta pozitsiya ichidan tanlanadi, ko'rsatkichlar pozitsiyaga moslashadi, rasm markazida kanal logosi turadi.
5. **O'zbekiston poygasi** — ligamizning eng yaxshi olti menejeri mavsum davomida bir-birini qanday quvib o'tgani. Chiziqlar kesishgan joy — o'rin almashgan tur. Faqat 7 ta so'rov: jadvalning birinchi sahifasi va oltita menejerning tarixi.
6. **Harakat charti** — "kuchlilar nimani olyapti": oxirgi 3 turda top-1000 menejerda egaligi eng tez o'sgan futbolchilar. Kuchlilardagi egalik bilan umumiy egalik orasidagi masofa — differential tug'iladigan joy. Ma'lumot differentiallar skaneri yig'adigan `elite_history.json` dan olinadi; menejerlar ro'yxati esa muzlatilgan (pastga qarang).

Hammasi **GitHub Actions**da, mutlaqo tekin ishlaydi. Server sotib olish shart emas.

---

## 1. Tez boshlash

### 1.1. Telegram bot yaratish

1. Telegramda [@BotFather](https://t.me/BotFather) ga yozing → `/newbot`
2. Nom va username bering → sizga **token** beradi (`123456789:AA...`)
3. Botni **@FPLUzbekistan** kanaliga **administrator** qilib qo'shing (kamida "Post messages" va "Edit messages of others" huquqlari bilan — xabarni tahrirlash uchun ikkinchisi shart emas, lekin o'z xabarini tahrirlash uchun bot admin bo'lishi kerak).
4. Xatolik ogohlantirishlari uchun: botga shaxsiy chatda `/start` yozing, so'ng [@userinfobot](https://t.me/userinfobot) dan o'z `chat_id` ingizni oling.

### 1.2. Repozitoriy

Avval **github.com** da yangi bo'sh repo yarating (README, .gitignore, litsenziya **qo'shmang**), keyin papkangizda:

```bash
git init
git add .
git commit -m "FPLUzbekistan bot"
git branch -M main
git remote add origin https://github.com/FOYDALANUVCHI/fpl-uzbekistan-bot.git
git push -u origin main
```

`gh` CLI o'rnatilgan bo'lsa, hammasi bitta buyruq bilan:

```bash
git init && git add . && git commit -m "FPLUzbekistan bot"
gh repo create fpl-uzbekistan-bot --public --source=. --push
```

> ⚠️ **Repozitoriy public bo'lsin.** GitHub Actions public repolarda cheksiz tekin, private repolarda esa oyiga faqat 2000 daqiqa — jonli bonus jarayoni buni tez tugatib qo'yadi. Token va boshqa maxfiy ma'lumotlar kodda emas, **Secrets** ichida saqlanadi, shuning uchun public repo xavfsiz.

**Push qilishdan oldin tekshiring:** `.env` fayl `.gitignore` da bor, ya'ni GitHub'ga tushmaydi. Ishonch hosil qilish uchun:

```bash
git status --short          # ro'yxatda .env ko'rinmasligi kerak
```

Agar tasodifan token bilan commit qilib yuborgan bo'lsangiz — repo'dan o'chirish yetarli emas, **BotFather → /revoke** orqali tokenni bekor qilib, yangisini oling.

### 1.3. Secrets qo'shish

Repo → **Settings → Secrets and variables → Actions → New repository secret**:

| Nom | Qiymat |
|---|---|
| `TELEGRAM_BOT_TOKEN` | BotFather bergan token |
| `TELEGRAM_CHANNEL_ID` | `@FPLUzbekistan` |
| `TELEGRAM_ADMIN_CHAT_ID` | sizning shaxsiy chat id (ixtiyoriy) |

### 1.4. Telegramda mock test

Kanalga tegmasdan, avval **o'zingizga** soxta ma'lumot yuborib ko'ring:

```bash
python -m tests.mock_demo --send
```

Agar xatolik chiqsa, avval diagnostikani ishga tushiring — u `.env` topilganmi, token to'g'rimi, bot kanalda administratormi, hammasini bir joyda ko'rsatadi:

```bash
python -m scripts.doctor
```

Bu `.env` dagi `TELEGRAM_ADMIN_CHAT_ID` ga yuboradi va quyidagilarni ketma-ket sinaydi:

1. Token to'g'riligi (`getMe`)
2. Narx tushishi posti
3. Narx ko'tarilishi posti
4. Jonli bonus xabari — yuboriladi, so'ng **8 soniyada bir marta 2 marta tahrirlanadi** (o'yin davom etyapti → gol → hammasi tugadi)

Eng muhimi 4-qadam: xabar **yangi post sifatida emas, o'sha xabarning o'zi o'zgarib** turishi kerak. Emoji 🔴 dan 🟢 ga aylanadi va "So'ngi yangilanish" vaqti yangilanadi.

Hammasi joyida bo'lsa, kanalga yuboring:

```bash
python -m tests.mock_demo --send --to @FPLUzbekistan
```

Kanalga yuborganda bot administrator ekanini va "Post messages" huquqi borligini ham tekshiradi. Test xabarlarini keyin qo'lda o'chirib tashlaysiz.

```bash
python -m tests.mock_demo --send --to @FPLUzbekistan --pause 20   # sekinroq kuzatish uchun
```

### 1.5. Birinchi haqiqiy ishga tushirish

Repo → **Actions → "Narx o'zgarishlari" → Run workflow**.

Birinchi ishga tushirishda bot faqat **boshlang'ich snapshot**ni oladi va hech narsa post qilmaydi — bu normal holat. Ertasi kunidan boshlab solishtira boshlaydi.

---

## 2. Lokal sinash (dry-run)

> **Dry-run uchun token kerak emas.** `--dry-run` rejimida bot Telegramga umuman ulanmaydi — matnni ekranga chiqaradi, xolos. `.env` faylsiz ham ishlaydi.

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m tests.mock_demo                        # internetsiz, soxta ma'lumot bilan namuna
python -m bot.price_changes --preview            # HAQIQIY ma'lumot bilan namuna
python -m bot.live_bonus --dry-run --once        # jonli xabarni bir marta chizib berish
python -m unittest discover -s tests             # bonus qoidalari testlari
```

Agar `Activate.ps1` ni PowerShell bloklasa, bir marta shu buyruqni bering:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

`cmd.exe` ishlatsangiz faollashtirish `.venv\Scripts\activate.bat` bo'ladi.

### macOS / Linux

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m tests.mock_demo
python -m bot.price_changes --preview
python -m bot.live_bonus --dry-run --once
python -m unittest discover -s tests
```

### Qaysi buyruq nima qiladi

| Buyruq | Internet | Nima ko'rsatadi |
|---|---|---|
| `python -m tests.mock_demo` | kerak emas | Soxta ma'lumot bilan ikkala post turi ham |
| `python -m bot.price_changes --preview` | kerak | Haqiqiy futbolchilar va narxlar bilan namuna |
| `python -m bot.live_bonus --dry-run --once` | kerak | Bugungi o'yinlar bo'yicha jonli xabar (o'yin bo'lmasa "o'yin yo'q" deydi) |
| `python -m bot.price_changes --dry-run` | kerak | Haqiqiy ish jarayoni: snapshot bilan solishtiradi |
| `python -m bot.compare --dry-run --force` | kerak | Solishtirish chartini chizadi va `data/charts/` ga saqlaydi (Telegramga yubormaydi) |
| `python -m bot.elite_movers --dry-run --force` | kerak emas* | Harakat chartini chizadi (*tarix fayli to'lgan bo'lsa) |
| `python -m bot.race --dry-run --force` | kerak | Poyga chartini chizadi va `data/charts/` ga saqlaydi |
| `python -m bot.differentials --backfill 8` | kerak | GW8 uchun egalikni muzlatilgan ro'yxat bo'yicha to'ldiradi (~1000 so'rov, post chiqmaydi) |

**Muhim nuance:** `--dry-run` ni birinchi marta ishga tushirganingizda hech qanday post chiqmaydi — bu xato emas. Solishtirish uchun kechagi narxlar kerak, birinchi ishga tushishda bot faqat boshlang'ich snapshot oladi. Shuning uchun **birinchi sinov uchun `--preview` ni ishlating** — u snapshot'ga bog'liq emas va postni darhol chizib beradi.

### Token bilan sinash (ixtiyoriy)

Haqiqiy yuborishni sinamoqchi bo'lsangiz `.env` fayl yarating:

```powershell
copy .env.example .env
notepad .env
```

Ichida **qo'shtirnoq kerak emas**, bo'sh joy ham qo'ymang:

```ini
TELEGRAM_BOT_TOKEN=8123456789:AAH_bLaBlaBlaTokeningiz
TELEGRAM_CHANNEL_ID=@FPLUzbekistan
```

Xato variantlar: `TELEGRAM_BOT_TOKEN="812..."` (qo'shtirnoq token ichiga kirib ketadi), `TELEGRAM_BOT_TOKEN = 812...` (bo'sh joy).

> Notepad'da saqlaganda "Save as type" ni **All Files** qilib, nomini aniq `.env` deb yozing — aks holda Windows `.env.txt` qilib saqlab qo'yadi va bot uni ko'rmaydi. Fayl kengaytmalarini ko'rish uchun: Explorer → View → File name extensions.

---

## 3. Vaqt jadvali — "erta uyg'on, ichida kut"

### Muammo

GitHub Actions cron'ni **belgilangan daqiqada boshlashga kafolat bermaydi**. Bizning o'lchovlarimiz (78 ta ishga tushish):

| Workflow | O'rtacha kechikish | Median | Eng yomon |
|---|---|---|---|
| Jonli bonus | 17 daqiqa | 10 daqiqa | 102 daqiqa |
| Narx o'zgarishlari | **66 daqiqa** | 65 daqiqa | 76 daqiqa |

Ya'ni "aniq 06:00 da uyg'on" degan cron postni 07:06 da chiqarardi.

### Yechim

Cron'ning **aniqligiga** emas, **zaxirasiga** tayanamiz. Ish bir marta boshlangach, uning ichidagi vaqt aniq — `sleep` soniyagacha to'g'ri ishlaydi. Shuning uchun:

```
❌  aniq 06:00 da uyg'on        →  GitHub 07:06 da uyg'otadi  →  post kechikadi
✅  04:07 da uyg'on, ichida kut  →  GitHub 05:13 da uyg'otsa ham,
                                   jarayon 06:00:00 gacha kutib turadi
```

Har bir workflow shu tamoyilda ishlaydi:

| Post | Cron uyg'onadi | Jarayon ichida | Post chiqadi |
|---|---|---|---|
| Narx o'zgarishlari | 02:07 | `PRICE_POST_AT` gacha ushlab turadi, keyin solishtiradi | **06:00** |
| Jonli bonus | o'yindan ≤115 daqiqa oldin | birinchi o'yin boshlanishini uxlab kutadi | **o'yin boshlanishida** |
| Deadline statistikasi | o'yindan ≤200 daqiqa oldin | `T−40 daqiqa` gacha kutadi, so'ng ligalarni skanerlaydi | **T−40 daqiqa** |
| Narx bashorati | 22:50 | `--post-at 23:00`, so'ng 03:30 gacha yangilaydi | **23:00** |
| Differentiallar | 15:09 | `DIFF_POST_AT` gacha ushlab turadi | **20:00** |
| Solishtirish charti | 17:40 | deadline'ni ko'rib, post daqiqasini o'zi hisoblaydi | **20:30** (deadline'dan ≥3 soat oldin) |
| Harakat charti | 10:50, 19:30 | `MOVERS_POST_AT` gacha ushlab turadi | **19:40** (tur yopilgandan keyingi kun); deadline'ga sig'masa — o'sha kuni **11:00** |
| The Battle | 17:50 | tur sharhi chiqqanini kutadi | **18:00** (sharhdan kamida 1 soat keyin) |
| O'zbekiston poygasi | 16:50 | ochkolar yakunlanganini kutadi | **20:00** (tur yopilgandan ikki kun keyin); o'rta hafta turida — deadline kuni **17:00** |
| Tur sharhi | 11:30 | FPL tasdig'ini kuzatadi | **~13:05** (qishda ~14:05) |

**O'yin holati orqaga ketmaydi.** FPL API CDN orqali beriladi va ba'zan eski nusxani qaytaradi — shu sabab tugagan o'yin "hali boshlanmagan" bo'lib qolgan, sarlavha esa `YAKUNLANDI` dan `KUTILMOQDA` ga qaytgan edi. Endi har yangilanishda `merge_fixtures()` eski va yangi nusxani solishtirib, **ilgarilaganini** oladi: boshlangan o'yin qaytib boshlanmagan bo'lmaydi, hisob va statistika kamaymaydi. Yakuniy yangilanish ham tugamagan ko'rinishdagi nusxa kelsa xabarni tegmay qo'yadi.

**Yakuniy yangilanish o'tkazib yuborilsa.** Kun tugagach xabarni oxirgi marta yangilaydigan `--final` run biror sababga ko'ra ishlamay qolsa, ertasi kuni yangi xabar holat faylini qayta yozadi va eski xabar kanal tepasida qolib ketardi. Endi yangi xabar yaratilishidan oldin `retire_previous()` eski xabarni yakuniy holatga keltirib, pindan oladi.

**Jonli bonus — o'yin yo'q kunlari umuman ishlamaydi.** GitHub cron'ni shartli qilib bo'lmaydi, shuning uchun ishning birinchi qadami `scripts/matchday.py` — u bitta so'rov bilan "bugun o'yin bormi yoki oxirgi o'yin tugaganiga `LIVE_ACTIVE_AFTER` (12) soatdan kam vaqt o'tdimi" deb qaraydi. Javob yo'q bo'lsa qolgan hamma qadam o'tkazib yuboriladi — na kuzatuv, na cron kechikishi haqida ogohlantirish.

**Harakat charti — menejerlar ro'yxati muzlatiladi.** Reytingning eng tepasi har turda almashadi. Agar har hafta "o'sha paytdagi top-1000" skanerlansa, egalikdagi o'sish ikki narsadan iborat bo'ladi: kuchlilar haqiqatan sotib olgani **va** ro'yxat tarkibi almashgani. Ikkinchisi bir tomonga qiyshaygan — top-1000 ga aynan o'tgan turda ko'p ochko olgan futbolchiga ega menejerlar kiradi, ya'ni chart "kim ko'p ochko oldi" degan signalni takrorlay boshlaydi. Shuning uchun ro'yxat bir marta olinadi va `data/elite_cohort.json` ga yoziladi: har hafta **aynan o'sha 1000 menejer** skanerlanadi, maxraj o'zgarmaydi. Har safar joriy top-1000 bilan kesishma sanaladi — bu **faqat o'lchagich**, skaner baribir to'liq ro'yxat bo'yicha ketadi (tushib ketganlarni chiqarib tashlash aynan o'sha qiyshayishni qaytarardi). Qolganlar `ELITE_COHORT_MIN` (500) dan kam bo'lsa, ro'yxat o'sha turdan qaytadan olinadi va yangi turlar yangi belgi (`cohort`) bilan yoziladi. Chart faqat bir xil belgili turlarni solishtiradi, yetishmayotganlari esa o'sha zahoti to'ldiriladi (`MOVERS_BACKFILL`) — shu sababli ro'yxat yangilanganda post uzilib qolmaydi.

**Jamoa yangiliklari — bir xil xabar ikki marta chiqmaydi.** FPL ma'lumoti CDN orqali tarqatiladi va turli serverlar turli yoshdagi nusxani qaytaradi. Deadline oldidan bu sezilarli: bir so'rov "jarohat", keyingisi "tayyor", keyingisi yana "jarohat" deydi. Avval bot har bir farqni o'zgarish deb hisoblar va yarim soatda bir xil postni qaytarardi. Endi ikkita qoida ishlaydi. Birinchisi — o'zgarish ketma-ket `NEWS_CONFIRM` marta bir xil ko'rinsagina qabul qilinadi, bir martalik sakrash e'tiborsiz qoladi. Ikkinchisi — taqqoslash "oxirgi ko'rgan" holat bilan emas, **kanalga aytilgan** holat bilan qilinadi: aytilgandan keyin u yangilik bo'lmay qoladi, demak aynan bir xil xabar texnik jihatdan takrorlana olmaydi.

**Jamoa yangiliklari — tur ketayotganda jim turadi.** Deadline o'tgach tarkiblar qotadi: o'sha paytdagi jarohat xabari hech narsani o'zgartira olmaydi. Shuning uchun deadline'dan turning ochkolari yakunlanishigacha (oxirgi o'yindan keyingi kun, Britaniya vaqti bilan 09:00) post chiqmaydi. O'sha davrdagi o'zgarishlar yo'qolmaydi — taqqoslash nuqtasi joyida qoladi va tur yopilgach hammasi birdan chiqadi.

**Javobi kelmagan post — post turiga qarab.** 6-noyabrda deadline statistikasi ikki marta chiqdi: `sendMessage` Telegramga yetib bordi, javob esa taymautga uchradi, va qayta urinish ikkinchi nusxani yaratdi. Buni to'xtatgandim, lekin 14-noyabrda teskarisi bo'ldi — narx bashorati posti javobsiz qoldi va umuman chiqmadi. Endi qoida ikkiga bo'lingan. Ulanib bo'lmagan bo'lsa (so'rov serverga yetmagan) — qayta urinish har doim xavfsiz. Ulanib, javob kelmasa — faqat keyin **tahrirlanadigan** postlar bir marta qayta urinadi: narx bashorati tunda baribir yangilanadi, jonli xabar har daqiqada. Bir martalik postlar (tur sharhi, deadline statistikasi, differentiallar, chartlar) qayta urinmaydi — ularda takror nusxa battarroq. Telegram javobini kutish muddati 60 dan 120 soniyaga uzaytirildi: 60 kamlik qilgan edi.

**Nosozlik ko'rinadigan bo'ldi.** Avval Telegram ishlamay qolsa, adminga ogohlantirish ham yetib bormasdi va hamma narsa jimgina o'tib ketardi — 14-noyabrda aynan shunday bo'ldi. Endi har bir ogohlantirish GitHub Actions sahifasining tepasida qizil yozuv bo'lib ham chiqadi, ya'ni logni ochmasdan ko'rinadi.

**Tur sharhi — alohida holat.** 2026/27 dan FPL ochkolarni turning oxirgi o'yinidan keyingi kuni **Britaniya vaqti bilan 09:00** da yakuniy qiladi ("lockdown"). Toshkentda bu yozda 13:00, qishda 14:00 — ya'ni aniq soatni cron'ga yozib bo'lmaydi. Shuning uchun uyg'onib, har 3 daqiqada tekshiramiz va tayyor bo'lishi bilan chiqaramiz (`GW_REVIEW_UNTIL` gacha). Post oynasi `09:00-23:00` — tashqi cron 12:30 ga ham, 19:00 ga ham qo'yilsa ishlaydi. Tasdiq kelib, oyna yopiq bo'lsa, bot jim o'tib ketmaydi — adminga xabar yuboradi.

**Muhim:** `bootstrap-static` dagi `finished` bayrog'i lockdown'dan ancha keyin qo'yiladi — unga tayanib bo'lmaydi. Turning yakunlanganini `/event-status/` bo'yicha aniqlaymiz:

| Maydon | Yakunlanmagan | Yakunlangan |
|---|---|---|
| `points` | `"p"` (provisional) | `"r"` (results) |
| `bonus_added` | `false` | `true` |
| `leagues` | `"Updating"` | `""` |

Uchalasi ham tayyor bo'lgandagina post chiqadi. `leagues: "Updating"` ni ham kutamiz, chunki sharh liga jadvallarini o'qiydi — aks holda o'rinlar yarim hisoblangan holatda chiqib qolardi.

`data_checked` jarayonning eng oxirgi qadami va bir necha soat kechikadi — unga tayanmaymiz.

**CDN haqida.** FPL API'ni ketma-ket so'raganda turli serverlar turli yoshdagi nusxani qaytaradi — bitta so'rov "tayyor", keyingisi "tayyor emas" deyishi mumkin. Shuning uchun post chiqishidan oldin `GW_REVIEW_CONFIRM` (2) marta ketma-ket tasdiq talab qilinadi, orasida 30 soniya tanaffus bilan.

> **Zaxira qancha bo'lishi kerak?** Uyg'onish vaqti bilan post vaqti orasidagi masofa **o'lchangan eng yomon cron kechikishidan katta** bo'lishi shart. Bizda eng yomoni **202 daqiqa** — shuning uchun har bir postda kamida 3.5 soat zaxira qoldirilgan. Ilgari narx bashoratiga atigi 51 daqiqa berilgan edi va cron 70 daqiqa kechikkanida post umuman chiqmadi.

> **Bitta manba qoidasi.** Har bir postni **faqat bitta** narsa ishga tushirishi kerak. Tashqi cron va GitHub cron birga ishlaganda postlar ikki marta chiqib ketdi (narx bashorati, narx o'zgarishlari, hatto jonli xabar ikki nusxada yaratildi). Holat fayllari git orqali sinxronlanadi va bu ikki parallel run uchun yetarlicha tez emas.

> **Ikki qavatli himoya.** Cron kechikishi zaxiradan ham oshib ketsa, post **umuman chiqmasligi** kerak — kech chiqqanidan ko'ra chiqmagani yaxshi. Shuning uchun har bir cron postiga `--window` beriladi: narx bashorati faqat `20:00-01:00`, narx o'zgarishlari `05:00-09:00`, tur sharhi `09:00-19:00` oynasida chiqadi. Qo'lda ishga tushirilganda cheklov yo'q.
>
> Takror postga qarshi ham **kalendar kuniga emas, "kecha"ga** qaraladi. Kecha yarim tunda emas, `PRICE_WATCH_NIGHT_ENDS` (12:00) da tugaydi: 23:00 dagi post va uning tongi 03:30 gacha bo'lgan yangilanishlari bitta kechada qoladi, ertasi kechqurun esa albatta yangi post chiqadi.
>
> Ilgari bu o'tgan soatlar bilan o'lchanardi (`PRICE_WATCH_REPEAT_HOURS = 20`) va ikki marta xato berdi: 28-avgustda 00:17 dagi post ertalab "yangi kun" deb qaytadan chiqdi; 1-sentyabrda esa teskarisi bo'ldi — soatlik yangilanishlar `posted_at` ni tongi 03:00 ga surib qo'ygani uchun ertasi kechqurun 20 soat to'lmadi va yangi post o'rniga **kechagi xabar tahrirlandi**. Endi `posted_at` postning o'z vaqtida qotib qoladi, oxirgi tahrir esa alohida `updated_at` da yoziladi.

> **Yarim tun tuzog'i.** `waiter.local_time_today("23:00")` har doim shu vaqtning **eng yaqin** nusxasini qaytaradi (±12 soat ichida). Bo'lmasa 23:44 ga qo'yilgan cron 16 daqiqa kechikib 00:05 da uyg'onsa, "23:00 gacha kut" degani 23 soat kutish bo'lib qolardi va job timeout'da o'lardi.

Har birida **zaxira cron** ham bor — GitHub ba'zan rejalashtirilgan run'ni umuman tashlab ketadi. Holat fayllari tufayli ikki marta post chiqmaydi.

### Yon foyda: uyg'onishlar soni 5 barobar kamaydi

| | Ilgari | Hozir |
|---|---|---|
| Jonli bonus | 56 ta/kun | 13 ta/kun |
| Deadline statistikasi | 56 ta/kun | 5 ta/kun |
| Qolganlari | 6 ta/kun | 10 ta/kun |
| **Jami** | **~118 ta/kun** | **~28 ta/kun** |

Bu o'z-o'zidan kechikishni kamaytiradi: GitHub bitta repodan kelayotgan so'rovlarni ham hisobga oladi. Ochiq (public) repoda daqiqalar cheksiz va tekin, shuning uchun "uxlab turgan" ish hech narsaga tushmaydi.

Cron daqiqalari ham ataylab **g'alati** tanlangan (`:07`, `:11`, `:13`, `:23`, `:41`, `:44`): `:00`, `:15`, `:30`, `:45` — butun dunyo bo'yicha eng band daqiqalar, aynan o'sha paytda kechikish eng katta bo'ladi.

### Jonli bonus: 115 daqiqa va 1 daqiqa — bu ikki xil narsa

| Nima | Qanchada bir | Nima uchun |
|---|---|---|
| **Cron uyg'onishi** | har **90 daqiqada**, 08:11–21:41 UTC | "Bugun o'yin bormi?" deb qarash uchun |
| **`LIVE_START_LEAD`** | **115 daqiqa** | O'yingacha shundan kam qolgan bo'lsa jarayon chiqmaydi, kutadi |
| **Xabar yangilanishi** | har **1 daqiqada** | Kanaldagi post shu tezlikda tahrirlanadi |

115 > 90 bo'lgani muhim: uyg'onishlar orasidagi masofadan kattaroq, shuning uchun **har bir o'yin albatta qamrab olinadi**.

Yangilanish tezligini `LIVE_INTERVAL` (soniyada) bilan o'zgartirasiz. 60 soniyadan pastga tushirishni tavsiya qilmayman: FPL API'ni ortiqcha yuklaydi va Telegram tahrirlash limitiga yaqinlashadi.

### Tashqi cron (asosiy ishga tushirish)

GitHub cron'i 8-10 soatgacha kechikadigan bo'lib qolgach, postlar **tashqaridan** ishga tushiriladi: cron-job.org belgilangan daqiqada GitHub API'ga `workflow_dispatch` so'rovini yuboradi va ish navbatga tushmasdan darhol boshlanadi.

**GitHub cron'lari butunlay olib tashlandi.** Ular zaxira sifatida qoldirilgan edi, lekin kechikib kelgan cron tashqi cron chiqargan postni ikkinchi marta chiqarib yuborardi — holat fayli git orqali saqlangani uchun ikkita run bir-birini har doim ham ko'ra olmaydi. Endi har bir workflow faqat `workflow_dispatch` bilan ishga tushadi.

To'liq sozlash yo'riqnomasi: [`docs/tashqi-cron.md`](docs/tashqi-cron.md).

Tashqi chaqiruv `scheduled: true` kirituvchisini yuboradi — workflow uni cron bilan bir xil ko'radi (kutish, oyna, kuzatuv rejimi hammasi ishlaydi).

### Kechikishni o'lchash

Har ishga tushishda bot `data/cron_log.csv` ga yozib boradi. Hisobot:

```bash
git pull                              # Actions yozgan loglarni oling
python -m scripts.cron_delay --report
```

Ikkita ustun bor va ular boshqa-boshqa narsa:

- **`delay_seconds`** — GitHub cron'ning haqiqiy kechikishi (run yaratilgan vaqt vs rejalashtirilgan vaqt).
- **`queued_seconds`** — run yaratilgandan keyin job navbatda turgan vaqt. Bu cron aybi emas: masalan jonli bonus jarayoni 5 soat ishlab, `concurrency` guruhini band qilib turadi va keyingi uyg'onish navbatda kutadi.

Ogohlantirish chegarasi endi **90 daqiqa** (`CRON_ALERT_MINUTES`) — kechikish post vaqtiga ta'sir qilmagani uchun har 20 daqiqalik kechikishda xabar kelishi shart emas.

> Qo'lda ishga tushirilgan (`Run workflow`) holatlar hisobga olinmaydi — faqat cron bo'yicha ishga tushishlar yoziladi.

### FPL narx o'zgarishi vaqti

FPL narxlarni **Britaniya vaqti bilan 01:30** da o'zgartiradi:

| Mavsum | Britaniya vaqti | UTC | Toshkent |
|---|---|---|---|
| Yozgi (BST) | 01:30 | 00:30 | 05:30 |
| Qishgi (GMT) | 01:30 | 01:30 | 06:30 |

Kuzatuv rejimi ikkalasini ham o'zi hal qiladi: o'zgarishni ko'rmaguncha `PRICE_WATCH_UNTIL` (07:30) gacha kutadi. Yozda o'zgarish 05:30 da topiladi va post 06:00 da chiqadi; qishda o'zgarish 06:30 da topiladi va post o'sha zahoti chiqadi.

---

## 4. Fayllar

```
bot/
  config.py         # sozlamalar (.env / GitHub Secrets)
  fpl_api.py        # FPL API bilan ishlash
  telegram.py       # sendMessage / editMessageText, xatolik ogohlantirishi
  storage.py        # JSON holat fayllari (atomik yozish)
  bonus.py          # BPS -> bonus ochko (teng holatlar qoidasi bilan)
  defcon.py         # Defensive Contribution ochkolari
  formatting.py     # post matnlarini yig'ish
  waiter.py         # "erta uyg'on, ichida kut" — cron kechikishiga qarshi
  price_changes.py  # 1-vazifa: kunlik narx o'zgarishlari
  live_bonus.py     # 2-vazifa: jonli bonus ochkolar
  differentials.py  # tur oralig'idagi differentiallar posti + so'rovnoma
  charts.py         # matplotlib bilan PNG chizish (FPL haqida bilmaydi)
  compare.py        # deadline oldidagi "A vs B" radar chart posti
  elite_cohort.py   # muzlatilgan 1000 menejer ro'yxati (o'lchov barqarorligi)
  elite_movers.py   # top-1000 egaligidagi harakat charti
  race.py           # liga yetakchilarining poyga charti
assets/
  logo.png          # chartdagi suv belgisi va pastdagi logotip
data/
  prices.json       # kechagi narxlar snapshot'i (Actions o'zi commit qiladi)
  live_message.json # bugungi jonli xabar id'si
  cron_log.csv      # cron kechikish tarixi
  differentials.json # qaysi tur uchun differentiallar chiqarilgani
  elite_history.json # top-1000 egaligi, tur-tur (kelajakdagi chartlar uchun)
  compare.json       # qaysi tur uchun chart chiqarilgani
  elite_cohort.json  # skanerlanadigan 1000 menejer (entry_id lari)
  elite_movers.json  # qaysi tur uchun harakat charti chiqarilgani
  race.json          # qaysi tur uchun poyga charti chiqarilgani
  charts/            # vaqtinchalik PNG fayllar (.gitignore da)
.github/workflows/  # ikkita cron
scripts/
  commit_state.sh   # holat fayllarini repoga commit qiladi
  cron_delay.py     # cron kechikishini o'lchaydi va hisobot beradi
  matchday.py       # bugun jonli kuzatuv kerakmi (workflow darvozasi)
tests/
```

Holat fayllari (`data/`) workflow tomonidan avtomatik repoga commit qilinadi — shu sababli baza yoki tashqi xotira kerak emas. Bu bir yo'la yana bir foyda beradi: GitHub 60 kun harakatsiz repolarda cron'ni o'chirib qo'yadi, kunlik commit buni oldini oladi.

---

## 5. Sozlash

Barcha sozlamalar `.env` yoki GitHub Secrets/Variables orqali:

| O'zgaruvchi | Standart | Nima qiladi |
|---|---|---|
| `DRY_RUN` | `false` | `true` — Telegramga yubormaydi |
| `CHANNEL_TAG` | `@FPLUzbekistan` | Post oxiridagi taq |
| `BOT_PROMO` | `@FPLUzbekistan_bot — Sizning tahlillaringizga ko'makchi` | Kanal nomidan oldingi iqtibos; bo'sh bo'lsa chiqmaydi |
| `BATTLE_LINKS` | `1125484=https://t.me/msafff` | The Battle postida jamoa nomlariga havola: `entry=havola,…`; ekspertlar jamoasi doim kanalimizga |
| `PRICE_HASHTAG` | `#PriceChanges` | Narx posti hashtagi |
| `PRICE_SHOW_TEAM` | `false` | `true` — `Cherki (MCI) (£6.5M)` ko'rinishi |
| `PRICE_POST_AT` | `06:00` | `--watch` rejimida post aynan shu vaqtda chiqadi |
| `PRICE_WATCH_UNTIL` | `07:30` | Shu vaqtgacha o'zgarish bo'lmasa — post yo'q |
| `PRICE_POLL` | `120` | `--watch` necha soniyada bir tekshiradi |
| `PRICE_WATCH_NIGHT_ENDS` | `12:00` | "Kecha" shu vaqtda tugaydi — bittasida bitta post |
| `PRICE_WATCH_UPDATE_UNTIL` | `03:30` | Bashorat xabari shu vaqtgacha yangilanib turadi |
| `PRICE_WATCH_INTERVAL` | `3600` | Yangilanishlar orasidagi vaqt (soniya) |
| `PRICE_WATCH_NEW_MARK` | `🆕` | Keyin qo'shilganlar oldiga qo'yiladigan belgi |
| `LIVE_HASHTAG` | `#BonusPoints` | Jonli post hashtagi |
| `SHOW_CLOCK` | `true` | Hisob yonida o'yin daqiqasi chiqsinmi (`· 37'`) |
| `HALFTIME_LABEL` | `Tanaffus` | Birinchi bo'lim tugagach daqiqa o'rniga yoziladi |
| `HALFTIME_EMOJI` | `🟡` | Tanaffusda 🔴 o'rniga shu belgi turadi |
| `LIVE_GOAL_DROP_CONFIRM` | `3` | Gol bekor qilinsa (VAR) hisob shuncha yangilanishdan keyin tuzatiladi (~3 daqiqa) |
| `SHOW_BPS` | `true` | Bonus yonida BPS ko'rsatilsinmi (`3 · 34 BPS`) |
| `BPS_NOTE` | "BPS — Bonus ochkolar…" | Hashtagdan yuqorida chiqadigan izoh; bo'sh qilinsa chiqmaydi |
| `SHOW_DEFCON` | `true` | 🛡 DefCon qatori chiqsinmi |
| `DEFCON_TTL` | `120` | DefCon necha soniyada bir yangilanadi |
| `LIVE_INTERVAL` | `60` | Necha soniyada bir yangilanadi |
| `LIVE_MAX_MINUTES` | `300` | Bitta jarayon maksimal ish vaqti |
| `LIVE_FINISH_GRACE` | `10` | Oxirgi o'yin tugagach yana necha daqiqa kuzatadi (rasmiy bonus uchun) |
| `LIVE_START_LEAD` | `5` (workflow'da `115`) | O'yingacha shundan kam qolsa jarayon chiqmaydi, kutadi |
| `LIVE_ACTIVE_AFTER` | `12` | Oxirgi o'yindan keyin yana necha soat workflow ishga tushadi |
| `LIVE_PREKICK_POLL` | `60` | O'yingacha shuncha soniya qolganda uyqudan turadi |
| `STATS_WAKE_LEAD` | `300` (workflow'da `200`) | `--wait` rejimida shundan kam qolsa kutib turadi |
| `STATS_MAX_MINUTES` | `300` | Kutish rejimidagi jarayonning maksimal ish vaqti |
| `NEWS_MIN_OWNED` | `3` | Egaligi shundan past futbolchilar kuzatilmaydi, % |
| `NEWS_WINDOW` | `14:00-23:00` | Oddiy kunlardagi kuzatuv oynasi |
| `NEWS_RUSH_LEAD` | `360` | Deadline'gacha shuncha daqiqa qolganda tez-tez tekshiriladi |
| `NEWS_INTERVAL` | `300` | Intensiv rejimdagi tekshiruv oralig'i (soniya) |
| `NEWS_CONFIRM` | `2` | O'zgarish shuncha marta ketma-ket tasdiqlansagina chiqadi |
| `NEWS_MAX_ROWS` | `12` | Bitta postdagi maksimal qator |
| `NEWS_POST_GAP` | `60` | Kanaldagi oxirgi postdan (har qanday) keyin kamida necha daqiqa o'tsin; 0 — o'chiq |
| `NEWS_GAP_FREE_LEAD` | `60` | Deadline'ga shuncha daqiqa qolganda oraliq qoidasi ishlamaydi |
| `TELEGRAM_TIMEOUT` | `120` | Telegram javobini shuncha soniya kutadi |
| `ERROR_ALERT_AFTER` | `3` | Necha marta ketma-ket xatodan keyin ogohlantirsin |
| `CRON_ALERT_MINUTES` | `20` (workflow'da `90`) | Cron kechikishi haqida ogohlantirish chegarasi |
| `GW_REVIEW_UNTIL` | `22:00` | FPL tasdig'ini shu vaqtgacha kutadi |
| `LEAGUE_UPDATE_GRACE` | `120` | FPL `leagues: Updating` bayrog'i osilib qolsa, shuncha daqiqadan keyin unga qaralmaydi |
| `GW_REVIEW_POLL` | `180` | Tasdiqlanganini necha soniyada bir tekshiradi |
| `GW_REVIEW_CONFIRM` | `2` | Necha marta ketma-ket tasdiq talab qilinadi (CDN uchun) |
| `DIFF_POST_AT` | `20:00` | Differentiallar posti qachon chiqadi |
| `DIFF_LATEST` | `23:00` | Bundan kech bo'lsa post ertangi kunga suriladi |
| `DIFF_MAX_OWN` | `10` | "Differential" hisoblanish chegarasi, egalik % |
| `DIFF_MIN_POINTS` | `7` | O'tgan turda shundan kam olgani ro'yxatga tushmaydi |
| `DIFF_ELITE_TIERS` | `100,1000` | Avval top-100, ro'yxat kam chiqsa top-1000 skanerlanadi |
| `DIFF_TOP100_MIN` | `12` | Top ro'yxatda shundan ko'p bo'lsa qiziq deb hisoblanadi |
| `DIFF_RECENT_GWS` | `5` | 👑 bo'limi necha turlik natijaga qaraydi |
| `DIFF_RECENT_MIN` | `25` | Shu turlardagi jami ochko chegarasi |
| `DIFF_RECENT_HAUL` | `5` | "Yaxshi tur" shundan boshlanadi |
| `DIFF_RECENT_WEEKS` | `2` | Kamida nechta "yaxshi tur" bo'lishi kerak |
| `DIFF_ELITE_MIN_ROWS` | `3` | Shundan kam topilsa ro'yxat keyingi bosqichga kengayadi |
| `DIFF_LOCAL_LEAGUE` | `true` | "Bizning ligada" bo'limi chiqsinmi |
| `DIFF_POLL` | `true` | Postdan keyin so'rovnoma yuborilsinmi |
| `DIFF_POLL_MULTI` | `true` | So'rovnomada bir nechta variant tanlansa bo'ladimi |
| `DIFF_POLL_OPTIONS` | `3` | So'rovnomadagi futbolchilar soni |
| `ELITE_COHORT` | `true` | Menejerlar ro'yxati muzlatilsinmi (o'chirilsa har hafta yangi top-1000) |
| `ELITE_COHORT_MIN` | `500` | Ro'yxatdan shundan kam qolsa, yangisi olinadi |
| `ELITE_HISTORY` | `true` | Top-1000 egaligi tur-tur yozib borilsinmi |
| `ELITE_HISTORY_MIN` | `1` | Shundan past egalik tarixga yozilmaydi, % |
| `ELITE_HISTORY_KEEP` | `15` | Tarixda oxirgi nechta tur saqlansin |
| `COMPARE_POST_AT` | `20:30` | Chart qaysi soatda chiqadi |
| `COMPARE_LEAD` | `180` | Deadline'gacha eng kam zaxira (daqiqa) — post shundan oldingi oxirgi `COMPARE_POST_AT` da chiqadi |
| `COMPARE_MIN_LEAD` | `45` | Deadline'ga bundan kam qolsa chart umuman chiqmaydi |
| `COMPARE_MIN_TRANSFERS` | `20000` | Juftlikdagi ikkinchi futbolchi uchun eng kam transfer |
| `COMPARE_MIN_MINUTES` | `270` | Radar shkalasi shuncha daqiqa o'ynaganlar orasidan olinadi |
| `COMPARE_TREND_GWS` | `6` | Pastdagi chizikda nechta tur ko'rsatiladi |
| `COMPARE_MIN_GW` | `3` | Mavsum boshida chart chiqmaydi (/90 raqamlari shovqinli) |
| `CHART_LOGO` | `assets/logo.png` | Chartdagi logotip fayli |
| `MOVERS_WINDOW` | `3` | Harakat charti necha turlik o'zgarishga qaraydi |
| `MOVERS_MIN_EVENTS` | `3` | Tarixda shundan kam tur bo'lsa post chiqmaydi |
| `MOVERS_MIN_RISE` | `3` | Shundan kam o'sgani "harakat" hisoblanmaydi, % |
| `MOVERS_TOP_N` | `5` | Chartdagi futbolchilar soni |
| `MOVERS_POST_AT` | `19:40` | Harakat charti qachon chiqadi |
| `MOVERS_EARLY_AT` | `11:00` | 19:40 keyingi deadline'ga sig'masa — shu vaqtda |
| `MOVERS_DEADLINE_GAP` | `180` | Post deadline'dan kamida necha daqiqa oldin chiqishi kerak |
| `RACE_TOP_N` | `6` | Poyga chartidagi menejerlar soni (ranglar soni bilan chegaralangan) |
| `RACE_LEAD` | `48` | Ochkolar yakunlangandan shuncha soat o'tgach chiqadi |
| `RACE_POST_AT` | `20:00` | Poyga charti qachon chiqadi |
| `RACE_NATIONAL_LEAGUE` | `0` | Jadvaldagi "O'zbekistondan" ustuni uchun liga id; 0 bo'lsa `STATS_LEAGUES` dagi ikkinchisi olinadi |
| `LEAGUE_CODE` | — | Ligaga qo'shilish kodi; berilsa postda ko'rsatiladi |
| `MOVERS_BACKFILL` | `true` | Yetishmayotgan turlar o'z-o'zidan to'ldirilsinmi |
| `MOVERS_BACKFILL_MAX` | `3` | Bitta jarayonda ko'pi bilan nechta tur to'ldiriladi |
| `COMMON_HASHTAG` | `#FPL` | Har bir postning oxirida maxsus hashtagdan keyin turadi |
| `LOCAL_TZ` | `Asia/Tashkent` | Xabardagi vaqtlar shu zonada ko'rsatiladi |
| `MATCHDAY_TZ` | `Europe/London` | "O'yin kuni" shu zona bo'yicha aniqlanadi |

`MATCHDAY_TZ` nega London? Shanba kuni 19:30 (London) da boshlanadigan o'yin Toshkentda allaqachon **yakshanba 00:30** bo'ladi. London bo'yicha guruhlansa, o'sha kunning barcha o'yinlari bitta xabarda qoladi.

---

## 6. Bonus ochkolar qanday hisoblanadi

O'yin davomida FPL rasmiy bonusni bermaydi — faqat **BPS** (Bonus Points System) ko'rsatkichini beradi. Bot shu BPS'dan taxminiy bonusni hisoblaydi:

- eng yuqori BPS → 3, ikkinchi → 2, uchinchi → 1
- 1-o'rinda 2 kishi teng → ikkalasi 3, keyingisi 1 (2 berilmaydi)
- 1-o'rinda 3+ kishi teng → hammasi 3, boshqa hech kim olmaydi
- 2-o'rinda teng → hammasi 2, 1 berilmaydi
- 3-o'rinda teng → hammasi 1

O'yin tugagach FPL rasmiy `bonus` qiymatini beradi — o'shanda bot taxminiy hisobni tashlab, rasmiy raqamga o'tadi.

### DefCon (Defensive Contribution)

Har bir o'yin ostida DefCon ochkosini olgan futbolchilar alohida qatorda chiqadi:

```
🔴 Man City 2:1 Man Utd
Haaland (MCI) — 3 · 38 BPS
Khusanov (MCI) — 2 · 30 BPS
Casemiro (MUN) — 1 · 22 BPS
🛡 DefCon: Casemiro (MUN), Gvardiol (MCI), Khusanov (MCI)
```

Qoida (2025/26 da joriy etilgan, 2026/27 da o'zgarmagan):

| Pozitsiya | Chegara | Nima hisoblanadi |
|---|---|---|
| Himoyachi (DEF) | **10** | Clearances + blocks + interceptions + tackles (CBIT) |
| Yarim himoyachi / hujumchi (MID, FWD) | **12** | CBIT + ball recoveries (CBIRT) |
| Darvozabon (GK) | — | Bu ochkoni ololmaydi |

Bir o'yinda maksimum **2 ochko** — 20 ta harakat qilsa ham 2 ta beriladi.

Ma'lumot `/api/event/{gw}/live/` dan olinadi. Asosiy manba — FPL'ning o'z `defensive_contribution` identifikatori (o'yin bo'yicha aniq). Agar API uni bermasa, bot yuqoridagi qoida bo'yicha o'zi hisoblaydi — lekin faqat futbolchining o'sha turda bitta o'yini bo'lsa, chunki `stats` bloki tur bo'yicha yig'indi beradi va double gameweek'da ikki o'yin aralashib ketadi.

DefCon ma'lumoti `DEFCON_TTL` (standart 120 soniya) bo'yicha yangilanadi — bonusdan sekinroq, chunki bu so'rov ancha og'ir. Kerak bo'lmasa `SHOW_DEFCON=false` bilan o'chirasiz.

---

## 7. Boshqa hosting variantlari

GitHub Actions eng arzon (tekin) va eng oddiy yo'l, lekin cron kechikishi va 6 soatlik job limiti bor. Agar keyinchalik barqarorroq variant kerak bo'lsa:

| Variant | Narx | Izoh |
|---|---|---|
| **GitHub Actions** (hozirgi) | Tekin (public repo) | Sozlash oson, holat repoda. Cron 5–20 daqiqa kechikishi mumkin |
| **Oracle Cloud Free Tier** | Tekin (doimiy) | 4 CPU / 24 GB ARM VM. Karta biriktirish kerak, ro'yxatdan o'tish qiyinroq |
| **Hetzner / Contabo VPS** | ~4–5 $/oy | Eng barqaror. `systemd` timer + doimiy `live_bonus` xizmati |
| **Railway / Fly.io** | Tekin limit yoki ~5 $/oy | Docker bilan deploy oson |

VPS'ga o'tsangiz kod o'zgarmaydi — faqat cron o'rniga `systemd` ishlatiladi:

```ini
# /etc/systemd/system/fpl-price.timer
[Timer]
OnCalendar=*-*-* 06:00:00 Asia/Tashkent
```

va `live_bonus` ni `Restart=always` bilan doimiy xizmat qilib qo'yiladi (skript o'yin yo'q kunlari darhol chiqadi, shuning uchun tashqi cron ham kerak).

---

## 8. Tez-tez uchraydigan muammolar

| Muammo | Yechim |
|---|---|
| `Forbidden: bot is not a member of the channel chat` | Botni kanalga admin qilib qo'shing |
| Xabar tahrirlanmayapti | Bot admin bo'lishi va "Post messages" huquqi bo'lishi kerak |
| Cron ishlamayapti | Repo 60 kun harakatsiz bo'lsa GitHub cron'ni o'chiradi — Actions sahifasida qayta yoqing |
| Post ikki marta chiqdi | `data/live_message.json` commit bo'lmay qolgan — Actions loglarini tekshiring |
| Birinchi kuni post yo'q | Normal: birinchi ishga tushish faqat snapshot oladi. Darhol ko'rish uchun `--preview` |
| Windows: `UnicodeEncodeError` | Kodda tuzatilgan. Baribir chiqsa: `set PYTHONUTF8=1` yoki `chcp 65001` |
| Windows: emoji o'rniga kvadratchalar | Eski `cmd.exe` kamchiligi — Windows Terminal yoki PowerShell ishlating. Telegramda emoji baribir to'g'ri chiqadi |
| Windows: `.env` o'qilmayapti | `python -m scripts.doctor` ishga tushiring — sababini aytadi. Ko'pincha fayl `.env.txt` bo'lib saqlangan |
| `XATO: qabul qiluvchi topilmadi` | `.env` o'qilmagan. `python -m scripts.doctor` bilan tekshiring |
| `Sozlama yetishmayapti: TELEGRAM_BOT_TOKEN` | `--dry-run` yoki `--preview` bilan ishlating — ularga token kerak emas |

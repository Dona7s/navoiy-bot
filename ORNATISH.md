# Navoi Zentrum Berlin — Telegram bot: o'rnatish qo'llanmasi

Bu qo'llanma dasturchi bo'lmagan odam uchun yozilgan. Hammasini bir marta, taxminan 1–1,5 soatda sozlaysiz. Keyin bot o'zi ishlaydi.

## Bot nima qiladi

- 3 tilda ishlaydi: o'zbek, rus, nemis (foydalanuvchi o'zi tanlaydi).
- Menyu: Biz haqimizda, Kurslar, Narxlar, Savol-javoblar, Aloqa, Telegram kanal.
- **Ota-ona anketasi**: ism, telefon, shahar, bola ismi, yoshi (6–15), millati, o'zbek tili darajasi, oflayn/onlayn, qulay vaqt, bizni qayerdan eshitgani, izoh, GDPR roziligi. Bir nechta farzandni ketma-ket yozdirish mumkin.
- **Pedagog arizasi**: ism, telefon, email, shahar, ma'lumoti, tajribasi, tillar, format, bo'sh vaqti, o'zi haqida, CV fayl.
- Har bir anketa **bir vaqtning o'zida** ikki joyga tushadi:
  1. **Google Sheets** jadvaliga (varaqlar: "Ota-onalar", "Pedagoglar", "Savollar");
  2. **Telegram admin guruhingizga** darhol xabar bo'lib keladi, shuning uchun hech narsa e'tibordan chetda qolmaydi.
- Foydalanuvchi savol yozsa: bot javob beradi (FAQ yoki AI orqali). Javobni bilmasa, savolni admin guruhga yuboradi.
- **Admin javobi**: admin guruhdagi xabarga **reply** qilib yozasiz, bot javobingizni o'sha odamga yetkazadi.

## Narxi

| Nima | Narx |
|---|---|
| Telegram bot, Google Sheets, GitHub | bepul |
| Google Cloud server (bot 24/7 ishlaydigan joy) | server va disk bepul, IP manzil uchun oyiga taxminan 3,65 $ |
| AI javoblar (ixtiyoriy) | 1 ta javob taxminan 1–2 sent, oyiga 500 ta savol uchun taxminan 5–10 $ |

AI'siz ham bot to'liq ishlaydi: FAQ'dagi savollarga o'zi javob beradi, qolganini sizga yuboradi.

---

## 1-qadam. Telegram bot yaratish (BotFather)

1. Telegramda **@BotFather** ni oching va `/newbot` deb yozing.
2. Bot nomini yozing, masalan: `Navoi Zentrum Berlin`.
3. Bot username'ini yozing, oxiri `bot` bilan tugashi kerak, masalan: `NavoiZentrumBot`.
4. BotFather sizga **token** beradi (`1234567890:AAH...` ko'rinishida). Uni saqlab qo'ying va **hech kimga bermang**.
5. **Bot rasmi (avatar):** `/setuserpic` buyrug'ini yozing, botingizni tanlang va `assets/avatar.jpg` faylini yuboring. Markazning haqiqiy logotipi bo'lsa, o'shani yuborgan yaxshiroq.
6. Bot tavsifini (u "Start" tugmasidan oldin ko'rinadi) 3 tilda bot ishga tushganda **o'zi o'rnatadi**, shuning uchun BotFather'da yozish shart emas. Matnni o'zgartirmoqchi bo'lsangiz, `bot/texts.py` faylidagi `bot_description` qismini tahrirlang.

## 2-qadam. Admin guruhi

1. Telegramda yangi **guruh** oching, masalan: "Navoi — Arizalar". Kimlar javob beradigan bo'lsa, o'shalarni qo'shing.
2. Botingizni (`@NavoiZentrumBot`) shu guruhga a'zo qilib qo'shing.
3. Guruh ID raqamini bot ishga tushgandan keyin olasiz (5-qadamda): guruhga `/id` deb yozasiz va bot `Chat ID: -100...` deb javob beradi.

## 3-qadam. Google Sheets

**3.1. Jadval yarating**
1. [sheets.google.com](https://sheets.google.com) saytida yangi bo'sh jadval oching va unga nom bering: "Navoi Zentrum — Arizalar".
2. Brauzerdagi havoladan ID'ni ko'chirib oling. Havola `https://docs.google.com/spreadsheets/d/`**`1AbC...xyz`**`/edit` ko'rinishida bo'ladi, qalin qismi **GOOGLE_SHEET_ID** hisoblanadi.

Varaqlar va ustunlarni bot o'zi yaratadi, siz hech narsa yozmasangiz ham bo'ladi.

**3.2. Botga jadvalga yozish ruxsatini bering (service account)**

Bu qism biroz texnik, lekin faqat bir marta qilinadi:

1. [console.cloud.google.com](https://console.cloud.google.com) saytiga xuddi shu Google akkauntingiz bilan kiring.
2. Yuqoridagi loyiha tanlovidan **New Project** ni tanlang, nomi `navoi-bot` bo'lsin, keyin **Create** ni bosing.
3. Qidiruvga **Google Sheets API** deb yozing va **Enable** ni bosing. Keyin **Google Drive API** ni ham shu tarzda yoqing.
4. Menyudan **IAM & Admin → Service Accounts → Create service account** ga o'ting. Nomi `navoi-bot` bo'lsin, **Done** ni bosing.
5. Yaratilgan service account'ni oching, **Keys → Add key → Create new key → JSON** ni tanlang. Kompyuteringizga `.json` fayl yuklanadi.
6. Shu service account'ning email manzilini ko'chirib oling (`navoi-bot@navoi-bot-12345.iam.gserviceaccount.com` ko'rinishida).
7. Google Sheets jadvalingizga qayting, **Share** (Ulashish) tugmasini bosing, shu email'ni qo'shib, **Editor** huquqini bering.
8. Yuklangan `.json` faylni Notepad yoki TextEdit bilan oching va **butun matnni** nusxalang. Bu **GOOGLE_CREDENTIALS_JSON** bo'ladi.

> ⚠️ JSON faylni hech kimga yubormang va internetga joylamang. Bu jadvalingiz kaliti.

## 4-qadam. Kodni GitHub'ga joylash ✅ (bajarilgan)

Kod yopiq (private) repoga joylangan: [github.com/Dona7s/navoiy-bot](https://github.com/Dona7s/navoiy-bot). Bu qadamda sizdan hech narsa talab qilinmaydi.

> Maxfiy kalitlarni (token, JSON) hech qachon GitHub'ga yuklamang. Ular faqat serverdagi sozlamalarda turadi.

## 5-qadam. Google Cloud serverida ishga tushirish (24/7)

Bu qadam taxminan 30 daqiqa vaqt oladi. Hammasi brauzerda qilinadi.

### 5.1. To'lov kartasini ulash
1. [console.cloud.google.com](https://console.cloud.google.com) saytini oching va yuqoridan 3-qadamda yaratgan `navoi-bot` loyihasini tanlang.
2. Menyudan **Billing** bo'limiga kiring va bank kartangizni ulang. Yangi foydalanuvchilarga Google odatda 90 kunlik 300 $ bonus beradi, shuning uchun dastlabki oylarda IP manzil uchun ham pul yechilmaydi.
3. **Tavsiya:** **Billing → Budgets & alerts → Create budget** ni bosing va 5 $ chegara qo'ying. Xarajat bu chegaradan oshsa, emailingizga xabar keladi.

### 5.2. Server yaratish
1. Menyudan **Compute Engine → VM instances** ga o'ting. Birinchi marta kirganingizda **Enable** tugmasi chiqsa, bosing.
2. **Create instance** ni bosing va quyidagilarni to'ldiring. Bu sozlamalar bepul bo'lishi uchun **juda muhim**:

| Maydon | Qiymat |
|---|---|
| Name | `navoiy-bot` |
| Region | `us-central1 (Iowa)` (faqat `us-central1`, `us-west1` yoki `us-east1` bepul) |
| Machine type | **E2** seriyasi → `e2-micro` |
| Boot disk (OS and storage → Change) | Operatsion tizim: **Debian** (12 yoki 13). Disk turi: **Standard persistent disk**. Hajmi: **20 GB** |

   ⚠️ Disk turini albatta **Standard** qiling. Standart holatda "Balanced" tanlangan bo'ladi va u pullik.
3. Qolgan sozlamalarga tegmang va **Create** ni bosing. Bir daqiqadan keyin ro'yxatda yashil ✅ belgisi chiqadi.

### 5.3. Serverga GitHub'dan kodni olish ruxsatini berish
Repo yopiq (private) bo'lgani uchun server kodni olishi uchun "kalit" kerak. Quyidagi ikki yo'ldan birini tanlang:

**A) Eng oson yo'l: repo'ni ochiq (public) qilish.** Kodda hech qanday maxfiy narsa yo'q, tokenlar faqat serverda saqlanadi. Buning uchun [repo sozlamalari](https://github.com/Dona7s/navoiy-bot/settings) sahifasining eng pastida **Change visibility → Make public** ni bosing.

**B) Yopiq qoldirish: token yaratish.**
1. GitHub'da **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token** ga o'ting.
2. Name: `navoiy-server`. Expiration: **1 yil**.
3. Repository access bo'limida **Only select repositories** ni tanlang va `navoiy-bot` ni belgilang.
4. Permissions bo'limida **Contents: Read-only** ni tanlang, keyin **Generate token** ni bosing va tokenni nusxalang.

### 5.4. Serverga kirish va Google kalitini yuklash
1. VM ro'yxatida `navoiy-bot` qatoridagi **SSH** tugmasini bosing. Yangi qora oyna ochiladi, bu serverning "buyruq oynasi".
2. Oynaning yuqori o'ng burchagidagi **⬆ UPLOAD FILE** tugmasini bosing va 3-qadamda yuklab olgan Google `.json` kalit faylini tanlang.

### 5.5. O'rnatish buyrug'i
Qaysi yo'lni tanlaganingizga qarab, quyidagi buyruqni nusxalab, qora oynaga qo'ying (sichqonchaning o'ng tugmasi yoki **Ctrl+V**) va **Enter** ni bosing.

**A yo'li** (repo ochiq bo'lsa):
```
curl -fsSL https://raw.githubusercontent.com/Dona7s/navoiy-bot/main/deploy/install.sh | sudo bash
```

**B yo'li** (token bilan). `TOKEN` so'zining o'rniga o'z tokeningizni qo'ying:
```
git clone https://TOKEN@github.com/Dona7s/navoiy-bot.git && sudo bash navoiy-bot/deploy/install.sh
```
(Agar `git: command not found` degan xato chiqsa, avval `sudo apt-get install -y git` buyrug'ini bajaring.)

Skript bir necha savol beradi. Har bir javobni yozib, **Enter** ni bosing:
- **BOT_TOKEN**: BotFather bergan tokenni qo'ying.
- **ADMIN_CHAT_ID**: hozircha bo'sh qoldirib, **Enter** ni bosing.
- **GOOGLE_SHEET_ID**: 3.1-qadamdagi ID'ni qo'ying.
- **Anthropic API kaliti**: hozircha bo'sh qoldirib, **Enter** ni bosing.

3–5 daqiqadan keyin oynada **✅ Bot ishlayapti!** degan yozuv chiqadi.

### 5.6. Admin guruh ID'sini qo'shish
1. Telegram'da admin guruhingizga `/id` deb yozing. Bot `Chat ID: -100...` raqamini yuboradi.
2. SSH oynasida o'rnatish buyrug'ini **qayta** ishga tushiring. A yo'lida xuddi o'sha `curl ...` buyrug'ini, B yo'lida `sudo bash navoiy-bot/deploy/install.sh` buyrug'ini yozasiz.
3. Oldin kiritgan javoblar qavs ichida ko'rsatiladi, ularni o'zgartirmaslik uchun shunchaki **Enter** ni bosing. Faqat **ADMIN_CHAT_ID** savoliga guruh raqamini yozing.

### Foydali buyruqlar (SSH oynasida)
| Nima uchun | Buyruq |
|---|---|
| Botning jurnalini ko'rish (chiqish uchun Ctrl+C) | `sudo journalctl -u navoiy-bot -f` |
| Botni qayta ishga tushirish | `sudo systemctl restart navoiy-bot` |
| Sozlamalarni o'zgartirish (masalan, AI kalitini qo'shish) | o'rnatish buyrug'ini qayta ishga tushiring |

Server o'chib-yonsa ham bot o'zi qayta ishga tushadi. GitHub'da biror narsani o'zgartirsangiz, server buni **5 daqiqa ichida** o'zi olib, botni yangilaydi.

## 6-qadam. Sinab ko'ring ✅

Botni o'zingizning telefoningizda oching va quyidagilarni tekshiring:
- [ ] `/start` bosilganda til tanlash chiqadi, menyu ishlaydi.
- [ ] "📝 Farzandimni yozdirish" anketasini oxirigacha to'ldiring. Anketa Google Sheets'dagi "Ota-onalar" varag'iga va admin guruhga tushishi kerak.
- [ ] Admin guruhdagi shu xabarga **reply** qilib "Test javob" deb yozing. Javob botda sizga kelishi kerak.
- [ ] "👩‍🏫 Pedagog bo'lish" anketasini CV bilan to'ldiring. CV fayli guruhga kelishi kerak.
- [ ] Botga "Narxi qancha?" deb yozing. Bot javob berishi kerak.
- [ ] Botga "Shartnoma imzolaymizmi?" deb yozing. Bu savol guruhga borishi kerak.

## 7-qadam. AI javoblarni yoqish (ixtiyoriy)

AI yoqilganda bot erkin yozilgan savollarga ham (masalan: *"5 yoshli bolam bor, kelsa bo'ladimi?"*) o'zi, 3 tilda javob beradi. U faqat `content.yaml` faylidagi ma'lumotlar asosida javob beradi. Bilmagan narsasini to'qib chiqarmaydi, savolni adminga yuboradi.

1. [platform.claude.com](https://platform.claude.com) saytida ro'yxatdan o'ting va balansni to'ldiring (masalan, 10 $).
2. **API Keys → Create Key** ni bosing va kalitni nusxalang.
3. SSH oynasida o'rnatish buyrug'ini qayta ishga tushiring va AI kaliti savoliga shu kalitni qo'ying.
4. Xarajatni nazorat qilish uchun `AI_DAILY_LIMIT` bir odamga kuniga nechta AI javob berilishini belgilaydi (standart: 30). Console'da oylik limit ham qo'yishingiz mumkin.

Bot standart holatda eng aqlli model `claude-opus-5-5` dan foydalanadi. Xarajatni yanada kamaytirmoqchi bo'lsangiz, `AI_MODEL=claude-haiku-5-5` o'zgaruvchisini qo'shing. Bu model ancha arzon, oddiy savollarga ham yaxshi javob beradi.

Barcha savol va javoblar Google Sheets'dagi **"Savollar"** varag'ida saqlanadi. Shu ro'yxatdan odamlar nimalarni ko'p so'rashini ko'rib, FAQ'ni to'ldirib borasiz.

---

## Kundalik ishlash

**Yangi ariza kelganda** admin guruhga xabar keladi. Xabarga **reply** qilib javob yozing yoki ko'rsatilgan raqamga qo'ng'iroq qiling. Google Sheets'dagi **"Holat"** ustuniga "Qo'ng'iroq qilindi", "Sinov darsiga yozildi" kabi belgilarni o'zingiz yozib borasiz.

**Narx, manzil, FAQ'ni o'zgartirish:**
1. GitHub'da `navoiy-bot` repo'sini oching va `content.yaml` faylini tanlang.
2. Qalam ✏️ belgisini bosib, matnni o'zgartiring. Faqat qo'shtirnoq ichidagi matnlarni o'zgartiring.
3. **Commit changes** ni bosing. Server botni 5 daqiqa ichida o'zi yangilaydi.
4. `[TAXMINIY]` deb belgilangan barcha joylarni (narxlar, manzil, telefon, jadval) aniq ma'lumot bilan almashtirishni unutmang.

**Statistika:** admin guruhga `/stats` deb yozsangiz, nechta ariza va savol kelganini ko'rasiz.

**Anketa savollarini o'zgartirish:** savollar `bot/forms.py` faylida joylashgan. Biror savolni qo'shish yoki olib tashlash kerak bo'lsa, menga yozing, o'zgartirib beraman.

## Mini ilova: chiroyli anketa (bir marta yoqiladi)

Bot avvalgidek chat ko'rinishida ochiladi. **«📝 Farzandimni yozdirish»** tugmasi bot ichida chiroyli anketa sahifasini (mini ilova) ochadi (3 tilda, Navoiy portreti bilan). Menyuning pastki qatoridagi «💬 Chatda yozdirish» tugmasi esa chatdagi oddiy savol-javob anketasini boshlaydi. **«👩‍🏫 Pedagog bo'lish»** tugmasi ham pedagog arizasini mini ilovada ochadi; CV faylini bot yuborilgandan keyin chatda so'raydi (chatdagi ariza: /teacher). Sahifa bepul **GitHub Pages** orqali ishlaydi. Uni bir marta yoqish kerak:

1. GitHub'da `navoiy-bot` repo'sini oching va yuqoridagi **Settings** (⚙️ Sozlamalar) bo'limiga kiring.
2. Chap menyudan **Pages** ni tanlang.
3. **Source** qatorida **Deploy from a branch** ni tanlang.
4. **Branch** qatorida `main` va yonidagi papkadan `/docs` ni tanlab, **Save** ni bosing.
5. 1–2 daqiqadan keyin sahifa `https://dona7s.github.io/navoiy-bot/` manzilida ochiladi.

`content.yaml` da `webapp_url` yozilgan bo'lsa, «📝 Farzandimni yozdirish» doim mini ilovani ochadi (`webapp_url` ni bo'sh qoldirsangiz — yana chat-anketa). Yangi tugma ko'rinishi uchun botda /start ni bosing.

- Anketa yuborilgach, ma'lumot avvalgidek admin guruhga va Google Sheets'ga tushadi.
- Sahifa ishlamasa yoki ota-onaning Telegram'i eski bo'lsa, «💬 Chatda to'ldirish» tugmasi orqali oddiy chat-anketa ishlaydi.
- Mini ilovani o'chirish uchun `content.yaml` dagi `webapp_url` qatorini bo'sh qoldiring: `webapp_url: ""`.
- `content.yaml` dagi `webapp_mode: form` — ilova faqat anketani ochadi. `webapp_mode: full` qilsangiz, ilovada bosh sahifa ham bo'ladi: kurslar, narxlar, savol-javob, aloqa, sinov darsi va test.
- Sahifa fayllari `docs/` papkasida. Anketa savollari `bot/forms.py` dan olinadi. Savollar o'zgarsa, `python tools/build_webapp.py` buyrug'ini ishga tushirish kerak (menga yozsangiz, o'zim qilaman).

## Bepul sinov darsiga yozilish

Ota-ona menyuda **🗓 Bepul sinov darsi** tugmasini bosadi va bo'sh vaqtlardan birini tanlaydi. Keyin bola ismi, yoshi va telefon raqamini yozadi. Shundan so'ng:
- admin guruhga **"🗓 Yangi sinov darsi yozilishi"** xabari keladi (qaysi vaqt, nechta joy band);
- Google Sheets'da **"Sinov darslari"** varag'iga qator qo'shiladi;
- darsdan **bir kun oldin soat 18:00 da** bot ota-onaga eslatma yuboradi. Ota-ona "✅ Kelamiz" yoki "❌ Bekor qilish" ni bosadi, javobi admin guruhga keladi. Bekor qilingan joy yana bo'shaydi.

**Kim yozilganini ko'rish:** admin guruhga `/sinovlar` deb yozing.

**Bo'sh vaqtlarni o'zgartirish** (`content.yaml` faylidagi `trial:` bo'limi, GitHub'da qalam ✏️ bilan):

```yaml
trial:
  slots:
    - {day: sha, time: "10:00", seats: 4}   # har shanba 10:00, 4 ta joy
    - {day: ya,  time: "11:00", seats: 4}   # har yakshanba 11:00
  closed: ["2026-12-26", "2027-01-02"]     # dars bo'lmaydigan kunlar
```

- `day` — hafta kuni: `du` dushanba, `se` seshanba, `cho` chorshanba, `pa` payshanba, `ju` juma, `sha` shanba, `ya` yakshanba.
- `time` — soat (Berlin vaqti), `seats` — bitta darsga nechta bola.
- Yangi vaqt qo'shish uchun `- {day: ..., time: "...", seats: ...}` qatorini nusxalab qo'shing. Olib tashlash uchun qatorni o'chiring.
- `closed` — bayram yoki ta'til kunlari. Shu kunlar ro'yxatda ko'rinmaydi.
- `weeks_ahead` — necha hafta oldinga ko'rsatish, `min_hours_before` — darsga necha soat qolganda yozilish yopiladi, `remind_time` — eslatma soati.
- `place` — sinov darsi manzili. Bo'sh qolsa, asosiy manzil ko'rsatiladi.

Kanal postlari uchun to'g'ridan-to'g'ri havola: `https://t.me/NavoiZentrumBot?start=trial`

## 🎧 Audio ertaklar

Menyuda "🎧 Ertaklar" tugmasi bor. Ota-ona ertakni tanlaydi, bot ovozni yuboradi va tinglagandan keyin bolaga beriladigan savolni ko'rsatadi.

**Ovoz qo'shish (eng oson yo'l):**
1. Telegram'da botning o'ziga (shaxsiy chatda) ovozli xabar yoki audio fayl yuboring. Siz admin guruhining a'zosi bo'lishingiz kerak.
2. Bot "Bu qaysi ertak?" deb so'raydi. Ro'yxatdan tanlang yoki yangi nomini yozib yuboring.
3. Tamom: ertak darrov botda paydo bo'ladi.

Yana bir yo'l: audio faylni admin guruhiga izohi bilan yuboring, masalan `#ertak Zumrad va Qimmat`.

Admin guruhidagi buyruqlar: `/ertaklar` (ro'yxat va necha marta tinglangani), `/ertak_ochir Nomi` (ovozni o'chirish).

Ro'yxat, qisqacha mazmun va savollar `content.yaml` faylining `ertaklar:` qismida. Ovozi yo'q ertaklar 🔜 belgisi bilan ko'rinadi. Kanal uchun havola: `https://t.me/NavoiZentrumBot?start=ertak`

## Telegram kanal bilan bog'lash

1. Telegram kanal oching, masalan `@navoi_zentrum_berlin`, va uning havolasini `content.yaml` dagi `channel_url` qatoriga yozing.
2. Kanal postlariga bot havolasini qo'shing. Shunda o'quvchilar bir bosishda anketaga o'tadi:
   - Farzandni yozdirish uchun: `https://t.me/NavoiZentrumBot?start=enroll`
   - Pedagoglar uchun: `https://t.me/NavoiZentrumBot?start=teacher`
   - Bepul sinov darsi uchun: `https://t.me/NavoiZentrumBot?start=trial`
   - Daraja testi uchun: `https://t.me/NavoiZentrumBot?start=test`
   - Audio ertaklar uchun: `https://t.me/NavoiZentrumBot?start=ertak`
3. Kanal tavsifiga ham bot havolasini qo'ying: "Savollar va ro'yxatdan o'tish: @NavoiZentrumBot".

## Maxfiylik (GDPR / DSGVO)

- Anketa to'ldirishdan oldin bot rozilik so'raydi. Rozilik bo'lmasa, ma'lumot saqlanmaydi.
- `/privacy` buyrug'i orqali foydalanuvchi ma'lumotlarini o'chirishni so'rashi mumkin. So'rov admin guruhga keladi va siz tegishli qatorlarni Google Sheets'dan 30 kun ichida qo'lda o'chirasiz.
- Markaz rasmiy tashkilot sifatida veb-sayt yoki Telegram kanalida **Datenschutzerklärung** (maxfiylik siyosati) e'lon qilishi kerak. Unda ma'lumotlar Telegram, Google (server AQShda joylashgan) va (AI yoqilgan bo'lsa) Anthropic serverlarida qayta ishlanishi ko'rsatilishi lozim. Buni mutaxassis bilan tekshirtirib olish tavsiya etiladi.

## Muammo bo'lsa

| Belgisi | Sababi va yechimi |
|---|---|
| Bot javob bermayapti | SSH oynasida `sudo journalctl -u navoiy-bot -n 50` buyrug'i bilan jurnalni ko'ring. `BOT_TOKEN` to'g'ri kiritilganini tekshiring. |
| Admin guruhga xabar kelmayapti | `ADMIN_CHAT_ID` minus belgisi bilan to'liq yozilganini va bot guruhda a'zo ekanini tekshiring. |
| Sheets'ga yozilmayapti | Jadvalni service account email'iga **Editor** sifatida ulashganingizni, ikkala API yoqilganini tekshiring. Bu holatda ham arizalar admin guruhga baribir keladi. |
| Reply qilganda javob bormayapti | Aynan bot yuborgan xabarga (`#ID...` yozuvi bor xabarga) reply qiling. |

## Fayllar tuzilishi (ma'lumot uchun)

```
content.yaml        ← kurslar, narxlar, FAQ (siz tahrirlaysiz)
bot/texts.py        ← tugma va xabar matnlari (3 til)
bot/forms.py        ← anketa savollari
bot/handlers/       ← bot mantiqi
bot/ai.py           ← AI yordamchi
tests/              ← avtomatik testlar
.env.example        ← sozlamalar namunasi
deploy/install.sh   ← serverga o'rnatish skripti
Dockerfile          ← Railway/Docker uchun (zaxira variant)
```

Kompyuterda sinash (dasturchilar uchun): `pip install -r requirements.txt`, `.env.example` faylini `.env` ga nusxalab to'ldiring va `python -m bot.main` buyrug'ini ishga tushiring. Testlar: `pip install pytest && python -m pytest tests`.

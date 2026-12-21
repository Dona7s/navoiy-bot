"""Bot interfeysi matnlari (3 tilda).

Kurs, narx va FAQ ma'lumotlari bu yerda emas — ular `content.yaml` faylida.
"""

LANGS = ("uz", "ru", "de")
DEFAULT_LANG = "uz"

T: dict[str, dict[str, str]] = {
    # ---------- Umumiy ----------
    "choose_lang": {
        "uz": "Tilni tanlang / Выберите язык / Sprache wählen:",
        "ru": "Tilni tanlang / Выберите язык / Sprache wählen:",
        "de": "Tilni tanlang / Выберите язык / Sprache wählen:",
    },
    "welcome": {
        "uz": "Assalomu alaykum! 👋\n\n<b>Alisher Navoiy nomidagi ta'lim va madaniyat markazi</b>ga xush kelibsiz! 🇺🇿\n"
              "Berlinda, Germaniyada o'sayotgan bolalar uchun o'zbek tili va madaniyati darslari.\n\n"
              "📚 Kurslar va narxlar bilan tanishing\n"
              "🧩 Farzandingiz darajasini 2 daqiqada aniqlang\n"
              "📝 Bepul sinov darsiga yoziling\n\n"
              "Savolingiz bo'lsa — shunchaki yozing 😊",
        "ru": "Здравствуйте! 👋\n\nДобро пожаловать в <b>Центр образования и культуры имени Алишера Навои</b>! 🇺🇿\n"
              "Уроки узбекского языка и культуры в Берлине для детей, растущих в Германии.\n\n"
              "📚 Узнайте о курсах и ценах\n"
              "🧩 Определите уровень ребёнка за 2 минуты\n"
              "📝 Запишитесь на бесплатное пробное занятие\n\n"
              "Есть вопрос — просто напишите 😊",
        "de": "Herzlich willkommen! 👋\n\nSchön, dass Sie da sind — im <b>Alisher-Navoi-Zentrum für Bildung und Kultur</b>! 🇺🇿\n"
              "Usbekisch-Unterricht und Kultur in Berlin für Kinder, die in Deutschland aufwachsen.\n\n"
              "📚 Kurse und Preise entdecken\n"
              "🧩 Niveau Ihres Kindes in 2 Minuten testen\n"
              "📝 Zur kostenlosen Probestunde anmelden\n\n"
              "Fragen? Schreiben Sie einfach 😊",
    },
    "menu_hint": {
        "uz": "Quyidagi menyudan tanlang yoki savolingizni yozing 👇",
        "ru": "Выберите пункт меню или напишите вопрос 👇",
        "de": "Wählen Sie im Menü oder schreiben Sie Ihre Frage 👇",
    },
    # ---------- Menyu tugmalari ----------
    "btn_about": {"uz": "🏛 Biz haqimizda", "ru": "🏛 О нас", "de": "🏛 Über uns"},
    "btn_courses": {"uz": "📚 Kurslar", "ru": "📚 Курсы", "de": "📚 Kurse"},
    "btn_prices": {"uz": "💶 Narxlar", "ru": "💶 Цены", "de": "💶 Preise"},
    "btn_faq": {"uz": "❓ Savol-javoblar", "ru": "❓ Вопросы и ответы", "de": "❓ Häufige Fragen"},
    "btn_enroll": {"uz": "📝 Farzandimni yozdirish", "ru": "📝 Записать ребёнка", "de": "📝 Kind anmelden"},
    "btn_teacher": {"uz": "👩‍🏫 Pedagog bo'lish", "ru": "👩‍🏫 Стать педагогом", "de": "👩‍🏫 Lehrkraft werden"},
    "btn_contact": {"uz": "📞 Aloqa", "ru": "📞 Контакты", "de": "📞 Kontakt"},
    "btn_human": {"uz": "💬 Administratorga yozish", "ru": "💬 Написать администратору", "de": "💬 Verwaltung schreiben"},
    "btn_channel": {"uz": "📢 Telegram kanalimiz", "ru": "📢 Наш Telegram-канал", "de": "📢 Unser Telegram-Kanal"},
    "btn_lang": {"uz": "🌐 Til", "ru": "🌐 Язык", "de": "🌐 Sprache"},
    "btn_cancel": {"uz": "❌ Bekor qilish", "ru": "❌ Отмена", "de": "❌ Abbrechen"},
    "btn_skip": {"uz": "⏭ O'tkazib yuborish", "ru": "⏭ Пропустить", "de": "⏭ Überspringen"},
    "btn_share_phone": {"uz": "📱 Raqamimni yuborish", "ru": "📱 Отправить мой номер", "de": "📱 Meine Nummer senden"},
    "btn_back_menu": {"uz": "⬅️ Menyu", "ru": "⬅️ Меню", "de": "⬅️ Menü"},
    # ---------- Ma'lumot ----------
    "contact_info": {
        "uz": "📍 Manzil: {address}\n📞 Telefon: {phone}\n✉️ Email: {email}\n📢 Kanal: {channel}",
        "ru": "📍 Адрес: {address}\n📞 Телефон: {phone}\n✉️ Email: {email}\n📢 Канал: {channel}",
        "de": "📍 Adresse: {address}\n📞 Telefon: {phone}\n✉️ E-Mail: {email}\n📢 Kanal: {channel}",
    },
    "channel_text": {
        "uz": "📢 Telegram kanalimizga obuna bo'ling — maqolalar, yangiliklar, tadbirlar va foydali ma'lumotlar:\n{url}",
        "ru": "📢 Подпишитесь на наш Telegram-канал — статьи, новости, мероприятия и полезное:\n{url}",
        "de": "📢 Abonnieren Sie unseren Telegram-Kanal — Artikel, Neuigkeiten, Veranstaltungen:\n{url}",
    },
    "faq_title": {
        "uz": "❓ Ko'p so'raladigan savollar. Savolni tanlang:",
        "ru": "❓ Частые вопросы. Выберите вопрос:",
        "de": "❓ Häufige Fragen. Bitte wählen:",
    },
    "faq_more": {
        "uz": "Boshqa savolingiz bo'lsa — shunchaki yozing.",
        "ru": "Если есть другой вопрос — просто напишите.",
        "de": "Haben Sie eine andere Frage? Schreiben Sie einfach.",
    },
    "after_info_enroll": {
        "uz": "Farzandingizni yozdirmoqchimisiz?",
        "ru": "Хотите записать ребёнка?",
        "de": "Möchten Sie Ihr Kind anmelden?",
    },
    # ---------- Anketalar: umumiy ----------
    "form_parent_intro": {
        "uz": "📝 Ajoyib! Bir necha savol beraman (2–3 daqiqa). Istalgan vaqtda «❌ Bekor qilish» tugmasini bosishingiz mumkin.",
        "ru": "📝 Отлично! Задам несколько вопросов (2–3 минуты). В любой момент можно нажать «❌ Отмена».",
        "de": "📝 Prima! Ich stelle Ihnen ein paar Fragen (2–3 Minuten). Sie können jederzeit «❌ Abbrechen» tippen.",
    },
    "form_teacher_intro": {
        "uz": "👩‍🏫 Rahmat, pedagoglarni izlayapmiz! Bir necha savol beraman (3–4 daqiqa).",
        "ru": "👩‍🏫 Спасибо, мы ищем педагогов! Задам несколько вопросов (3–4 минуты).",
        "de": "👩‍🏫 Danke, wir suchen Lehrkräfte! Ich stelle Ihnen ein paar Fragen (3–4 Minuten).",
    },
    "form_cancelled": {
        "uz": "Anketa bekor qilindi. Istalgan vaqtda qaytadan boshlashingiz mumkin.",
        "ru": "Анкета отменена. Можно начать заново в любое время.",
        "de": "Formular abgebrochen. Sie können jederzeit neu beginnen.",
    },
    "form_bad_input": {
        "uz": "Iltimos, quyidagi tugmalardan birini tanlang 👇",
        "ru": "Пожалуйста, выберите один из вариантов ниже 👇",
        "de": "Bitte wählen Sie eine der Optionen unten 👇",
    },
    "form_bad_phone": {
        "uz": "Telefon raqami noto'g'ri ko'rinadi. Masalan: +49 151 12345678 yoki «📱 Raqamimni yuborish» tugmasini bosing.",
        "ru": "Номер выглядит неверно. Пример: +49 151 12345678 или нажмите «📱 Отправить мой номер».",
        "de": "Die Nummer scheint ungültig. Beispiel: +49 151 12345678 oder tippen Sie «📱 Meine Nummer senden».",
    },
    "form_bad_email": {
        "uz": "Email noto'g'ri ko'rinadi. Masalan: ism@gmail.com",
        "ru": "Email выглядит неверно. Пример: name@gmail.com",
        "de": "Die E-Mail-Adresse scheint ungültig. Beispiel: name@gmail.com",
    },
    "form_bad_age": {
        "uz": "Iltimos, yoshni raqam bilan kiriting yoki tugmani tanlang (6–15).",
        "ru": "Пожалуйста, укажите возраст числом или выберите кнопку (6–15).",
        "de": "Bitte geben Sie das Alter als Zahl ein oder wählen Sie eine Taste (6–15).",
    },
    "form_bad_text": {
        "uz": "Iltimos, javobni matn ko'rinishida yozing.",
        "ru": "Пожалуйста, напишите ответ текстом.",
        "de": "Bitte antworten Sie mit Text.",
    },
    "form_bad_file": {
        "uz": "Iltimos, CV faylini (PDF/Word) yuboring yoki «⏭ O'tkazib yuborish» tugmasini bosing.",
        "ru": "Пожалуйста, отправьте файл резюме (PDF/Word) или нажмите «⏭ Пропустить».",
        "de": "Bitte senden Sie Ihren Lebenslauf (PDF/Word) oder tippen Sie «⏭ Überspringen».",
    },
    "form_age_outside": {
        "uz": "Darslarimiz 6–15 yoshli bolalar uchun. Shunday bo'lsa ham anketani qabul qilamiz — administrator siz bilan gaplashadi.",
        "ru": "Наши занятия для детей 6–15 лет. Анкету всё равно примем — администратор с вами свяжется.",
        "de": "Unsere Kurse sind für Kinder von 6–15 Jahren. Wir nehmen Ihre Anmeldung trotzdem auf — wir melden uns.",
    },
    "consent_text": {
        "uz": "🔒 Ma'lumotlarni qayta ishlashga rozilik\n\n"
              "Siz yuborgan ma'lumotlar faqat siz bilan bog'lanish va darslarni tashkil qilish uchun ishlatiladi, "
              "uchinchi shaxslarga berilmaydi (GDPR/DSGVO). Istalgan vaqtda /privacy buyrug'i orqali "
              "ma'lumotlaringizni o'chirishni so'rashingiz mumkin.\n\nRozimisiz?",
        "ru": "🔒 Согласие на обработку данных\n\n"
              "Ваши данные используются только для связи с вами и организации занятий и не передаются третьим лицам "
              "(GDPR/DSGVO). В любой момент можно запросить удаление данных командой /privacy.\n\nВы согласны?",
        "de": "🔒 Einwilligung zur Datenverarbeitung\n\n"
              "Ihre Angaben werden nur zur Kontaktaufnahme und Kursorganisation verwendet und nicht an Dritte "
              "weitergegeben (DSGVO). Über /privacy können Sie jederzeit die Löschung verlangen.\n\nSind Sie einverstanden?",
    },
    "consent_declined": {
        "uz": "Tushunarli. Roziliksiz anketani saqlay olmaymiz. Savollaringiz bo'lsa, yozing yoki {phone} raqamiga qo'ng'iroq qiling.",
        "ru": "Понятно. Без согласия мы не можем сохранить анкету. Если есть вопросы — пишите или звоните: {phone}.",
        "de": "Verstanden. Ohne Einwilligung können wir das Formular nicht speichern. Bei Fragen schreiben Sie uns oder rufen Sie an: {phone}.",
    },
    "confirm_title": {
        "uz": "Iltimos, ma'lumotlarni tekshiring:",
        "ru": "Пожалуйста, проверьте данные:",
        "de": "Bitte prüfen Sie Ihre Angaben:",
    },
    "btn_confirm": {"uz": "✅ Yuborish", "ru": "✅ Отправить", "de": "✅ Absenden"},
    "btn_restart": {"uz": "✏️ Qaytadan to'ldirish", "ru": "✏️ Заполнить заново", "de": "✏️ Neu ausfüllen"},
    "parent_done": {
        "uz": "✅ Rahmat! Anketa qabul qilindi.\nAdministratorimiz tez orada siz bilan bog'lanadi. 🤝\n\n"
              "Bu orada Telegram kanalimizga obuna bo'ling: {channel}",
        "ru": "✅ Спасибо! Анкета принята.\nАдминистратор скоро свяжется с вами. 🤝\n\n"
              "А пока подпишитесь на наш канал: {channel}",
        "de": "✅ Vielen Dank! Ihre Anmeldung ist eingegangen.\nWir melden uns in Kürze bei Ihnen. 🤝\n\n"
              "Abonnieren Sie inzwischen unseren Kanal: {channel}",
    },
    "btn_add_child": {"uz": "➕ Yana bir farzandni qo'shish", "ru": "➕ Добавить ещё ребёнка", "de": "➕ Weiteres Kind anmelden"},
    "teacher_done": {
        "uz": "✅ Rahmat! Arizangiz qabul qilindi. Ko'rib chiqib, siz bilan bog'lanamiz. 🌟",
        "ru": "✅ Спасибо! Заявка принята. Мы рассмотрим её и свяжемся с вами. 🌟",
        "de": "✅ Vielen Dank! Ihre Bewerbung ist eingegangen. Wir prüfen sie und melden uns. 🌟",
    },
    "save_error": {
        "uz": "⚠️ Kechirasiz, texnik xatolik. Ma'lumotlaringiz administratorga yuborildi. Muammo bo'lsa: {phone}",
        "ru": "⚠️ Извините, техническая ошибка. Данные переданы администратору. Если что — звоните: {phone}",
        "de": "⚠️ Entschuldigung, ein technischer Fehler. Ihre Daten wurden an die Verwaltung weitergeleitet. Bei Problemen: {phone}",
    },
    # ---------- Administrator bilan aloqa ----------
    "human_prompt": {
        "uz": "💬 Xabaringizni yozing — administratorga yetkazaman. Javob shu yerga keladi.",
        "ru": "💬 Напишите сообщение — я передам администратору. Ответ придёт сюда.",
        "de": "💬 Schreiben Sie Ihre Nachricht — ich leite sie weiter. Die Antwort kommt hierher.",
    },
    "human_sent": {
        "uz": "✅ Xabaringiz administratorga yuborildi. Tez orada javob beramiz.",
        "ru": "✅ Сообщение передано администратору. Скоро ответим.",
        "de": "✅ Ihre Nachricht wurde weitergeleitet. Wir antworten bald.",
    },
    "handoff": {
        "uz": "Bu savolga aniq javobni administratorimiz beradi. Savolingizni unga yubordim — javob shu yerga keladi. 🙏",
        "ru": "На этот вопрос точно ответит наш администратор. Я передал(а) ему ваш вопрос — ответ придёт сюда. 🙏",
        "de": "Diese Frage beantwortet Ihnen unsere Verwaltung. Ich habe sie weitergeleitet — die Antwort kommt hierher. 🙏",
    },
    "admin_reply_prefix": {
        "uz": "💬 Administrator javobi:",
        "ru": "💬 Ответ администратора:",
        "de": "💬 Antwort der Verwaltung:",
    },
    "rate_limited": {
        "uz": "Bugun juda ko'p savol berdingiz 🙂 Savolingizni administratorga yubordim.",
        "ru": "Сегодня было много вопросов 🙂 Я передал(а) ваш вопрос администратору.",
        "de": "Heute gab es schon viele Fragen 🙂 Ich habe Ihre Frage an die Verwaltung weitergeleitet.",
    },
    "privacy": {
        "uz": "🔒 Maxfiylik\n\nAnketadagi ma'lumotlar faqat markaz administratsiyasida saqlanadi va faqat siz bilan "
              "bog'lanish uchun ishlatiladi. Ma'lumotlaringizni o'chirish uchun quyidagi tugmani bosing.",
        "ru": "🔒 Конфиденциальность\n\nДанные из анкеты хранятся только у администрации центра и используются только "
              "для связи с вами. Чтобы удалить данные, нажмите кнопку ниже.",
        "de": "🔒 Datenschutz\n\nIhre Angaben werden nur von der Verwaltung des Zentrums gespeichert und nur zur "
              "Kontaktaufnahme genutzt. Zur Löschung tippen Sie unten.",
    },
    "btn_delete_data": {"uz": "🗑 Ma'lumotlarimni o'chiring", "ru": "🗑 Удалите мои данные", "de": "🗑 Meine Daten löschen"},
    "delete_requested": {
        "uz": "✅ So'rovingiz qabul qilindi. Ma'lumotlaringiz 30 kun ichida o'chiriladi.",
        "ru": "✅ Запрос принят. Ваши данные будут удалены в течение 30 дней.",
        "de": "✅ Ihre Anfrage ist eingegangen. Ihre Daten werden innerhalb von 30 Tagen gelöscht.",
    },
    # ---------- Daraja testi ----------
    "btn_tales": {"uz": "🎧 Ertaklar", "ru": "🎧 Сказки", "de": "🎧 Märchen"},
    "btn_tales_more": {"uz": "📚 Boshqa ertaklar", "ru": "📚 Другие сказки", "de": "📚 Weitere Märchen"},
    "tales_intro": {
        "uz": "🎧 <b>Ertaklar va she'rlar</b>\n\nFarzandingiz bilan birga tinglang: o'zbekcha ertak va she'rlar "
              "bola tilini eng yoqimli yo'l bilan boyitadi. Uxlashdan oldin bitta ertak — ajoyib odat! 🌙\n\n"
              "🎧 — ovozi bor, 🔜 — tez orada",
        "ru": "🎧 <b>Сказки и стихи</b>\n\nСлушайте вместе с ребёнком: узбекские сказки и стихи — самый приятный "
              "способ развивать язык. Одна сказка перед сном — прекрасная привычка! 🌙\n\n"
              "🎧 — есть аудио, 🔜 — скоро",
        "de": "🎧 <b>Märchen und Gedichte</b>\n\nHören Sie gemeinsam mit Ihrem Kind: usbekische Märchen und Gedichte "
              "sind der schönste Weg, die Sprache zu stärken. Ein Märchen vor dem Schlafengehen — eine tolle "
              "Gewohnheit! 🌙\n\n🎧 — mit Audio, 🔜 — bald verfügbar",
    },
    "tales_empty": {
        "uz": "🎧 Ertaklar bo'limi tez orada ochiladi!",
        "ru": "🎧 Раздел сказок скоро откроется!",
        "de": "🎧 Die Märchen-Rubrik startet bald!",
    },
    "tale_question": {
        "uz": "🤔 <b>Tinglagandan keyin so'rang:</b> {q}",
        "ru": "🤔 <b>После прослушивания спросите ребёнка:</b> {q}",
        "de": "🤔 <b>Fragen Sie Ihr Kind danach:</b> {q}",
    },
    "tale_soon": {
        "uz": "🔜 Bu ertakning ovozi tez orada qo'shiladi.",
        "ru": "🔜 Аудио этой сказки скоро появится.",
        "de": "🔜 Das Audio zu diesem Märchen kommt bald.",
    },
    "btn_quiz": {"uz": "🧩 Darajani aniqlash testi", "ru": "🧩 Тест на уровень", "de": "🧩 Niveau-Test"},
    "quiz_intro": {
        "uz": "🧩 <b>O'zbek tili sayohati!</b>\n\nFarzandingizni yoningizga chaqiring 👧🧒 8 ta rasmli savol, 3 bosqich: "
              "so'zlar → o'qish → grammatika va maqol. Har to'g'ri javob uchun ⭐ yulduz, oxirida esa "
              "<b>shaxsiy diplom</b> 🏅\n\nRasmni ko'rsating va farzandingiz aytgan javobni bosing. Bilmasa — «🤷 Bilmaydi», "
              "bu ham normal! 😊\n\n✍️ <b>Farzandingizning ismini yozing</b> — diplomga yozamiz:",
        "ru": "🧩 <b>Путешествие по узбекскому языку!</b>\n\nПозовите ребёнка 👧🧒 8 вопросов с картинками, 3 этапа: "
              "слова → чтение → грамматика и пословица. За каждый правильный ответ — ⭐, а в конце — "
              "<b>именной диплом</b> 🏅\n\nПокажите картинку и нажмите ответ ребёнка. Не знает — «🤷 Не знает», "
              "это нормально! 😊\n\n✍️ <b>Напишите имя ребёнка</b> — мы впишем его в диплом:",
        "de": "🧩 <b>Die Usbekisch-Reise!</b>\n\nHolen Sie Ihr Kind dazu 👧🧒 8 Bildfragen, 3 Etappen: "
              "Wörter → Lesen → Grammatik und Sprichwort. Für jede richtige Antwort gibt es ⭐, am Ende eine "
              "<b>persönliche Urkunde</b> 🏅\n\nZeigen Sie das Bild und tippen Sie die Antwort Ihres Kindes. Weiß es etwas nicht — "
              "«🤷 Weiß nicht», ganz normal! 😊\n\n✍️ <b>Schreiben Sie den Namen Ihres Kindes</b> — er kommt auf die Urkunde:",
    },
    "btn_quiz_noname": {"uz": "▶️ Ismsiz boshlash", "ru": "▶️ Начать без имени", "de": "▶️ Ohne Namen starten"},
    "quiz_go": {"uz": "Zo'r! {name}, boshladik! 🚀", "ru": "Отлично! {name}, начинаем! 🚀",
                "de": "Super! {name}, los geht's! 🚀"},
    "quiz_right": {"uz": "✅ To'g'ri! Barakalla! {answer}", "ru": "✅ Верно! Молодец! {answer}",
                   "de": "✅ Richtig! Super! {answer}"},
    "quiz_wrong": {"uz": "Hechqisi yo'q! To'g'ri javob: {answer}", "ru": "Ничего! Правильный ответ: {answer}",
                   "de": "Macht nichts! Richtig wäre: {answer}"},
    "quiz_result_name": {"uz": "🏅 <b>{name}</b> uchun diplom tayyor!", "ru": "🏅 Диплом для <b>{name}</b> готов!",
                         "de": "🏅 Die Urkunde für <b>{name}</b> ist fertig!"},
    "btn_quiz_share": {"uz": "📤 Do'stlarga ulashish", "ru": "📤 Поделиться с друзьями", "de": "📤 Mit Freunden teilen"},
    "quiz_share_text": {"uz": "Farzandingizning o'zbek tili darajasini 2 daqiqada aniqlang! 🧩",
                        "ru": "Узнайте уровень узбекского у вашего ребёнка за 2 минуты! 🧩",
                        "de": "Testen Sie das Usbekisch-Niveau Ihres Kindes in 2 Minuten! 🧩"},
    "quiz_result": {
        "uz": "🏁 Natija: {stars} {score}/{total}\n\n{praise}\n\n👉 Tavsiya: <b>{group}</b>\n\n"
              "<i>Aniq darajani birinchi bepul sinov darsida o'qituvchi aniqlaydi.</i>",
        "ru": "🏁 Результат: {stars} {score}/{total}\n\n{praise}\n\n👉 Рекомендуем: <b>{group}</b>\n\n"
              "<i>Точный уровень преподаватель определит на первом бесплатном пробном занятии.</i>",
        "de": "🏁 Ergebnis: {stars} {score}/{total}\n\n{praise}\n\n👉 Empfehlung: <b>{group}</b>\n\n"
              "<i>Das genaue Niveau stellt die Lehrkraft in der ersten kostenlosen Probestunde fest.</i>",
    },
    "btn_quiz_enroll": {"uz": "📝 Shu guruhga yozdirish", "ru": "📝 Записать в эту группу", "de": "📝 Für diese Gruppe anmelden"},
    "btn_quiz_again": {"uz": "🔁 Qaytadan", "ru": "🔁 Ещё раз", "de": "🔁 Nochmal"},
    # ---------- Mini ilova (chiroyli anketa) ----------
    "btn_app": {"uz": "✨ Mini ilova", "ru": "✨ Мини-приложение", "de": "✨ Mini-App"},
    "webapp_hint": {
        "uz": "📝 Anketani ikki usulda to'ldirishingiz mumkin:\n\n"
              "✨ Pastdagi «📝 Farzandimni yozdirish» tugmasi — chiroyli forma ochiladi.\n"
              "💬 Yoki shu yerda, chatda savol-javob tarzida 👇",
        "ru": "📝 Анкету можно заполнить двумя способами:\n\n"
              "✨ Кнопка «📝 Записать ребёнка» внизу — откроется удобная форма.\n"
              "💬 Или прямо здесь, в чате, вопрос за вопросом 👇",
        "de": "📝 Sie können das Formular auf zwei Arten ausfüllen:\n\n"
              "✨ Unten „📝 Kind anmelden“ — ein schönes Formular öffnet sich.\n"
              "💬 Oder hier im Chat, Frage für Frage 👇",
    },
    "teacher_webapp_hint": {
        "uz": "👩‍🏫 Pedagog arizasini pastdagi «👩‍🏫 Pedagog bo'lish» tugmasi orqali chiroyli formada to'ldiring.\n"
              "💬 Yoki shu yerda, chatda savol-javob tarzida 👇",
        "ru": "👩‍🏫 Заполните заявку педагога в удобной форме — кнопка «👩‍🏫 Стать педагогом» внизу.\n"
              "💬 Или прямо здесь, в чате 👇",
        "de": "👩‍🏫 Füllen Sie die Bewerbung im Formular aus — Button „👩‍🏫 Lehrkraft werden“ unten.\n"
              "💬 Oder hier im Chat 👇",
    },
    "teacher_webapp_cv": {
        "uz": "✅ Anketangiz qabul qilindi! Oxirgi qadam: CV (rezyume) bo'lsa, shu yerga fayl qilib yuboring.",
        "ru": "✅ Анкета получена! Последний шаг: если есть резюме, отправьте его сюда файлом.",
        "de": "✅ Formular erhalten! Letzter Schritt: Wenn Sie einen Lebenslauf haben, senden Sie ihn hier als Datei.",
    },
    "btn_enroll_chat": {"uz": "💬 Chatda yozdirish", "ru": "💬 Запись в чате", "de": "💬 Im Chat anmelden"},
    "btn_chat_form": {"uz": "💬 Chatda to'ldirish", "ru": "💬 Заполнить в чате", "de": "💬 Im Chat ausfüllen"},
    "webapp_bad": {
        "uz": "😔 Anketa to'liq kelmadi. Iltimos, qaytadan urinib ko'ring yoki chatda to'ldiring.",
        "ru": "😔 Анкета пришла не полностью. Попробуйте ещё раз или заполните в чате.",
        "de": "😔 Das Formular kam unvollständig an. Bitte erneut versuchen oder im Chat ausfüllen.",
    },
    # ---------- Bepul sinov darsi ----------
    "btn_trial": {"uz": "🗓 Bepul sinov darsi", "ru": "🗓 Бесплатный пробный урок", "de": "🗓 Kostenlose Probestunde"},
    "trial_intro": {
        "uz": "🗓 <b>Bepul sinov darsi</b> ({minutes} daqiqa)\n\nFarzandingiz o'qituvchi va boshqa bolalar bilan "
              "tanishadi, o'qituvchi esa uning darajasini aniqlaydi.\n\nQulay vaqtni tanlang 👇",
        "ru": "🗓 <b>Бесплатный пробный урок</b> ({minutes} минут)\n\nРебёнок познакомится с преподавателем и "
              "другими детьми, а преподаватель определит его уровень.\n\nВыберите удобное время 👇",
        "de": "🗓 <b>Kostenlose Probestunde</b> ({minutes} Minuten)\n\nIhr Kind lernt die Lehrkraft und die anderen "
              "Kinder kennen, und die Lehrkraft bestimmt sein Niveau.\n\nWählen Sie einen passenden Termin 👇",
    },
    "trial_existing": {
        "uz": "📌 Siz yozilgansiz: <b>{when}</b> — {child}",
        "ru": "📌 Вы записаны: <b>{when}</b> — {child}",
        "de": "📌 Sie sind angemeldet: <b>{when}</b> — {child}",
    },
    "trial_none": {
        "uz": "😔 Hozircha bo'sh vaqt qolmadi. Anketani to'ldiring — joy bo'shashi bilan siz bilan bog'lanamiz.",
        "ru": "😔 Сейчас свободных мест нет. Заполните анкету — мы свяжемся с вами, как только появится место.",
        "de": "😔 Zurzeit sind keine Termine frei. Füllen Sie die Anmeldung aus — wir melden uns, sobald ein Platz frei wird.",
    },
    "trial_left": {"uz": "{n} joy", "ru": "мест: {n}", "de": "{n} frei"},
    "trial_full": {
        "uz": "Bu vaqtda joy qolmadi 😔 Boshqa vaqtni tanlang.",
        "ru": "На это время мест уже нет 😔 Выберите другое.",
        "de": "Dieser Termin ist leider voll 😔 Bitte wählen Sie einen anderen.",
    },
    "trial_picked": {
        "uz": "Tanlandi: <b>{when}</b> ✅\n\nEndi bir nechta qisqa savol.",
        "ru": "Выбрано: <b>{when}</b> ✅\n\nТеперь несколько коротких вопросов.",
        "de": "Gewählt: <b>{when}</b> ✅\n\nJetzt noch ein paar kurze Fragen.",
    },
    "trial_confirm": {
        "uz": "Tekshiring:\n\n🗓 {when}\n🧒 {child}, {age} yosh\n📱 {phone}\n📍 {place}\n\n"
              "<i>«Yozilish» tugmasini bosib, ma'lumotlaringiz markazga yuborilishiga rozilik bildirasiz (/privacy).</i>",
        "ru": "Проверьте:\n\n🗓 {when}\n🧒 {child}, {age} лет\n📱 {phone}\n📍 {place}\n\n"
              "<i>Нажимая «Записаться», вы соглашаетесь на передачу данных в центр (/privacy).</i>",
        "de": "Bitte prüfen:\n\n🗓 {when}\n🧒 {child}, {age} Jahre\n📱 {phone}\n📍 {place}\n\n"
              "<i>Mit „Anmelden“ stimmen Sie der Weitergabe Ihrer Daten an das Zentrum zu (/privacy).</i>",
    },
    "btn_trial_book": {"uz": "✅ Yozilish", "ru": "✅ Записаться", "de": "✅ Anmelden"},
    "trial_done": {
        "uz": "🎉 Yozildingiz!\n\n🗓 <b>{when}</b>\n📍 {place}\n\nDarsdan bir kun oldin eslatma yuboramiz. "
              "Rejangiz o'zgarsa, pastdagi tugma bilan bekor qiling — joyni boshqa bolaga beramiz.",
        "ru": "🎉 Вы записаны!\n\n🗓 <b>{when}</b>\n📍 {place}\n\nЗа день до урока пришлём напоминание. "
              "Если планы изменятся, отмените запись кнопкой ниже — место отдадим другому ребёнку.",
        "de": "🎉 Sie sind angemeldet!\n\n🗓 <b>{when}</b>\n📍 {place}\n\nEinen Tag vorher erinnern wir Sie. "
              "Falls sich etwas ändert, sagen Sie bitte unten ab — dann geben wir den Platz weiter.",
    },
    "btn_trial_cancel": {"uz": "❌ Bekor qilish", "ru": "❌ Отменить", "de": "❌ Absagen"},
    "btn_trial_yes": {"uz": "✅ Kelamiz", "ru": "✅ Придём", "de": "✅ Wir kommen"},
    "trial_reminder": {
        "uz": "🔔 Eslatma: ertaga <b>{when}</b> — {child} uchun bepul sinov darsi.\n📍 {place}\n\nKelasizmi?",
        "ru": "🔔 Напоминание: завтра <b>{when}</b> — бесплатный пробный урок для {child}.\n📍 {place}\n\nВы придёте?",
        "de": "🔔 Erinnerung: morgen <b>{when}</b> — kostenlose Probestunde für {child}.\n📍 {place}\n\nKommen Sie?",
    },
    "trial_see_you": {"uz": "Ajoyib, kutamiz! 😊", "ru": "Отлично, ждём вас! 😊", "de": "Super, wir freuen uns! 😊"},
    "trial_cancelled": {
        "uz": "Yozilish bekor qilindi. Boshqa vaqt tanlash uchun «🗓 Bepul sinov darsi» tugmasini bosing.",
        "ru": "Запись отменена. Чтобы выбрать другое время, нажмите «🗓 Бесплатный пробный урок».",
        "de": "Die Anmeldung wurde storniert. Für einen neuen Termin tippen Sie auf „🗓 Kostenlose Probestunde“.",
    },
    "trial_gone": {
        "uz": "Bu yozilish endi amalda emas.", "ru": "Эта запись уже не действует.",
        "de": "Diese Anmeldung ist nicht mehr aktiv.",
    },
    # ---------- Bot profili (Telegram'da "Start"dan oldin ko'rinadi) ----------
    "bot_name": {
        "uz": "Alisher Navoiy nomidagi ta'lim va madaniyat markazi",
        "ru": "Центр образования и культуры имени Алишера Навои",
        "de": "Alisher-Navoi-Zentrum für Bildung und Kultur",
    },
    "bot_description": {
        "uz": "🏛 Alisher Navoiy nomidagi ta'lim va madaniyat markazi, Berlin.\n\n"
              "Germaniyadagi 6–15 yoshli bolalar uchun o'zbek tili, adabiyoti va madaniyati darslari.\n\n"
              "✅ Kurslar va narxlar\n🧩 Bolangiz darajasini aniqlash testi\n📝 Onlayn ro'yxatdan o'tish\n👩‍🏫 Pedagoglar uchun vakansiyalar\n\n"
              "«Start» tugmasini bosing 👇",
        "ru": "🏛 Центр образования и культуры имени Алишера Навои, Берлин.\n\n"
              "Узбекский язык, литература и культура для детей 6–15 лет в Германии.\n\n"
              "✅ Курсы и цены\n🧩 Тест на уровень ребёнка\n📝 Онлайн-запись\n👩‍🏫 Вакансии для педагогов\n\n"
              "Нажмите «Старт» 👇",
        "de": "🏛 Alisher-Navoi-Zentrum für Bildung und Kultur, Berlin.\n\n"
              "Usbekische Sprache, Literatur und Kultur für Kinder von 6–15 Jahren in Deutschland.\n\n"
              "✅ Kurse und Preise\n🧩 Niveau-Test für Ihr Kind\n📝 Online-Anmeldung\n👩‍🏫 Stellen für Lehrkräfte\n\n"
              "Tippen Sie auf «Start» 👇",
    },
    "bot_short": {
        "uz": "Berlindagi bolalar uchun o'zbek tili va madaniyati markazi. Kurslar, test, ro'yxatdan o'tish.",
        "ru": "Узбекский язык и культура для детей в Берлине. Курсы, тест, запись.",
        "de": "Usbekisch und Kultur für Kinder in Berlin. Kurse, Niveau-Test, Anmeldung.",
    },
    "yes": {"uz": "✅ Ha", "ru": "✅ Да", "de": "✅ Ja"},
    "no": {"uz": "❌ Yo'q", "ru": "❌ Нет", "de": "❌ Nein"},
}


def t(key: str, lang: str, **kwargs) -> str:
    entry = T[key]
    text = entry.get(lang) or entry[DEFAULT_LANG]
    return text.format(**kwargs) if kwargs else text


def all_variants(key: str) -> set[str]:
    """Tugma matnining barcha tillardagi variantlari (qaysi tilda bosilganini bilish uchun)."""
    return set(T[key].values())

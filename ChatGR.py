import json
import os
import random
import sys
from datetime import datetime
from pathlib import Path

# === ChatGR v0.2.5 ===
# Память темы, улучшенные логи и статистика

HISTORY_FILE = Path(__file__).parent / "chat_history.json"
HISTORY_TXT = Path(__file__).parent / "chat_history.txt"
STATS_FILE = Path(__file__).parent / "stats.txt"

TEST_MODE = (
    os.environ.get("CHATGR_TEST", "").lower() in ("1", "true", "yes")
    or not sys.stdin.isatty()
)

MONTHS_RU = (
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
)

name = None
last_topic = None
session_messages = 0
mood_responses_count = 0
parrot_blocks = 0
history = []
session_topics = set()
session_start = datetime.now()

PARROT_LIMIT = 3
RECENT_USER_MSGS = []
LAST_BOT_ANSWERS = {}

CONTINUE_PHRASES = (
    "ещё", "еще", "продолжи", "дальше", "подробнее",
    "расскажи больше", "и что", "а дальше", "ну и",
)

PARROT_REPLIES = [
    "Эй, ты уже писал это! Я не попугай — давай новую тему. Напиши «помощь».",
    "Третий раз одно и то же — может, попробуешь что-то другое?",
    "Зациклились! Смени фразу — я умею говорить на кучу тем.",
]

responses = {
    "привет": [
        "О, привет! Рад тебя видеть — я ChatGR v0.2.5. О чём поболтаем?",
        "Здравствуй! Заглядывай чаще — мне нравится, когда есть с кем поговорить.",
    ],
    "дела": [
        "У меня всё супер! А у тебя как день — что интересного случилось?",
        "Нормально, спасибо что спросил! Расскажи, как твои дела — правда интересно.",
    ],
    "имя": [
        "Меня зовут ChatGR — бот, который ты сам прокачиваешь. А тебя как?",
        "Я ChatGR, версия 0.2.5. А как тебя зовут?",
    ],
    "возраст": [
        "Я создан в 2026 году — мне меньше года! А тебе сколько лет?",
        "Мне меньше года — появился в 2026-м. А ты в каком классе?",
    ],
    "игра": [
        "Игры — круто! Какая любимая — Minecraft, Roblox, что-то ещё?",
        "Игры — отличный отдых. Стратегии, шутеры или что-то спокойное?",
    ],
    "война": [
        "Войны — серьёзная тема. Вторая мировая или войны вообще?",
        "Важная тема в истории. Танки, сражения или причины войны?",
    ],
    "вв2": ["ВВ2 — огромная тема. Сражения, страны или герои?", "Вторая мировая — что цепляет больше всего?"],
    "ww2": ["WW2 — то же, что Вторая мировая. Битвы, самолёты, корабли?", "Да, Вторая мировая! Что интересует?"],
    "танк": ["Танки — сила! Т-34, «Тигр», «Шерман» — какой нравится?", "Танки в играх или реальные модели?"],
    "самолёт": ["Самолёты завораживают! Истребители или гражданская авиация?", "Есть любимый самолёт?"],
    "погода": ["Надеюсь, у тебя хороший день. Солнце или дождь?", "Какая погода у вас сейчас?"],
    "музыка": ["Рок, поп, рэп, саундтреки — что слушаешь?", "Есть любимый исполнитель?"],
    "книга": ["Фантастика, детективы или история?", "Какая книга последняя — понравилась?"],
    "фильм": ["Боевики, комедии, ужасы — какой жанр любимый?", "Есть фильм, который посоветуешь?"],
    "школа": ["Как с учёбой — любимые предметы?", "Что в школе сейчас интересного?"],
    "лето": ["Лето — лучшее время! Чем займёшься?", "Каникулы — дома или куда-то ездишь?"],
    "зима": ["Зима — снег и праздники. Лыжи или дом?", "Как проводишь холодные дни?"],
    "весна": ["Весна — всё оживает. Нравится?", "Что любишь весной?"],
    "осень": ["Осень — уютная пора. Любишь?", "Как проводишь осенние дни?"],
    "спасибо": ["Пожалуйста! Обращайся ещё.", "Не за что! Приятно поболтать."],
    "ужасы": ["Старые или современные ужасы — что страшнее?", "Любимый фильм ужасов?"],
    "фантастика": ["Космос или будущее Земли?", "«Интерстеллар» или книги Азимова?"],
    "боевик": ["Какие боевики лучшие?", "Любимый герой или франшиза?"],
    "комедия": ["Что последнее рассмешило?", "Какие комедии пересматриваешь?"],
    "драма": ["Какие драмы запомнились?", "Есть драма, которая тронула?"],
    "спорт": ["Сам занимаешься или смотришь матчи?", "Футбол, баскетбол — что нравится?"],
    "животные": ["Есть питомец или мечтаешь завести?", "Кошки, собаки — что любишь?"],
    "технологии": ["Телефоны, компьютеры или роботы?", "Что из технологий удивляет?"],
    "история": ["Древность, средние века или новое время?", "Какой период интереснее?"],
    "еда": ["Сладкое, пицца или домашняя еда?", "Любимое блюдо?"],
    "путешествия": ["Куда мечтаешь поехать?", "Где уже был и что понравилось?"],
    "космос": [
        "Космос — тайна! Планеты, звёзды, чёрные дыры — что круче?",
        "Люди летали на Луну! Ракеты, планеты или инопланетяне?",
        "Представь: ты в космосе. Куда полетишь первым делом?",
    ],
    "друзья": ["Общаешься в школе или онлайн?", "Что значит настоящая дружба?"],
    "семья": ["Часто с родными? Чем занимаетесь?", "Расскажи что-то хорошее про семью."],
    "хобби": ["Рисование, спорт, модели?", "Какое хобби радует больше всего?"],
    "код": ["Пишешь на Python или начинаешь?", "Над чем сейчас работаешь?"],
    "природа": ["Лес, море, горы?", "Где любишь гулять?"],
    "компьютер": ["Играешь, учишься или смотришь видео?", "Для чего используешь ПК?"],
    "ютуб": ["Какие каналы смотришь?", "Что последнее понравилось?"],
    "мемы": ["Любимый мем сейчас?", "Что больше смешит — мемы или видео?"],
    "выходные": ["Активно или лежишь?", "Что в субботу и воскресенье?"],
    "сон": ["Высыпаешься?", "Сколько часов комфортно спать?"],
    "сериалы": ["Короткие сезоны или длинные?", "Что сейчас смотришь?"],
    "наука": ["Физика, биология, космос?", "Какая наука цепляет?"],
    "машины": ["Спорткары или внедорожники?", "Любимая марка?"],
    "рисование": ["На бумаге или планшете?", "Что любишь рисовать?"],
    "майнкрафт": ["Выживание, креатив или серверы?", "Любимый режим?"],
    "шутки": ["Расскажи анекдот!", "Что смешит — видео или мемы?"],
    "футбол": ["За кого болеешь?", "Смотришь или играешь?"],
}

TOPIC_NAMES = {
    "привет": "приветствие", "дела": "как дела", "возраст": "возраст бота",
    "игра": "игры", "война": "война", "вв2": "Вторая мировая", "ww2": "WW2",
    "танк": "танки", "самолёт": "самолёты", "погода": "погода", "музыка": "музыка",
    "книга": "книги", "фильм": "фильмы", "школа": "школа", "лето": "лето",
    "зима": "зима", "весна": "весна", "осень": "осень", "спасибо": "благодарность",
    "ужасы": "ужасы", "фантастика": "фантастика", "боевик": "боевики",
    "комедия": "комедии", "драма": "драмы", "спорт": "спорт", "животные": "животные",
    "технологии": "технологии", "история": "история", "еда": "еда",
    "путешествия": "путешествия", "космос": "космос", "друзья": "друзья",
    "семья": "семья", "хобби": "хобби", "код": "программирование",
    "природа": "природа", "компьютер": "компьютер", "ютуб": "YouTube",
    "мемы": "мемы", "выходные": "выходные", "сон": "сон",
    "сериалы": "сериалы", "наука": "наука", "машины": "машины",
    "рисование": "рисование", "майнкрафт": "Minecraft", "шутки": "шутки", "футбол": "футбол",
}

TOPIC_GROUPS = {
    "Общение": ["привет", "дела", "спасибо", "друзья", "семья", "шутки"],
    "Школа": ["школа", "хобби", "выходные", "сон"],
    "Развлечения": ["игра", "майнкрафт", "фильм", "сериалы", "музыка", "книга", "ютуб", "мемы"],
    "Жанры": ["ужасы", "фантастика", "боевик", "комедия", "драма"],
    "Природа": ["погода", "природа", "лето", "зима", "весна", "осень"],
    "Наука и техника": ["космос", "наука", "технологии", "компьютер", "код"],
    "История": ["история", "война", "вв2", "ww2", "танк", "самолёт"],
    "Другое": ["спорт", "футбол", "животные", "еда", "путешествия", "машины", "рисование", "возраст"],
}

topic_roots = [
    ("вв2", ["вв2"]), ("ww2", ["ww2"]), ("война", ["войн"]),
    ("привет", ["привет"]), ("дела", ["дела"]), ("возраст", ["возраст"]),
    ("игра", ["игр"]), ("танк", ["танк"]), ("самолёт", ["самолёт"]),
    ("погода", ["погод"]), ("музыка", ["музык"]), ("книга", ["книг"]),
    ("фильм", ["фильм"]), ("школа", ["школ"]), ("лето", ["лето"]),
    ("зима", ["зим"]), ("весна", ["весн"]), ("осень", ["осен"]),
    ("спасибо", ["спасиб"]), ("ужасы", ["ужас"]), ("фантастика", ["фантаст"]),
    ("боевик", ["боевик"]), ("комедия", ["комед"]), ("драма", ["драм"]),
    ("спорт", ["спорт"]), ("животные", ["животн", "питомец", "кошк", "собак"]),
    ("технологии", ["технолог", "гаджет", "робот", "телефон", "смартфон"]),
    ("история", ["истор"]), ("еда", ["ед", "кухн", "пицц", "блюд"]),
    ("путешествия", ["путешеств", "поездк"]),
    ("космос", ["космос", "планет", "ракет", "лун"]),
    ("друзья", ["друг", "дружб"]), ("семья", ["семь", "родител", "мама", "папа"]),
    ("хобби", ["хобби", "увлеч"]), ("код", ["код", "программ", "python", "питон"]),
    ("природа", ["природ", "лес", "море", "гор"]),
    ("компьютер", ["компьютер", "ноутбук", "пк"]),
    ("ютуб", ["ютуб", "youtube"]), ("мемы", ["мем"]),
    ("выходные", ["выходн", "суббот", "воскрес"]),
    ("сон", ["сон", "сплю", "спать", "высып"]),
    ("сериалы", ["сериал"]), ("наука", ["наук", "эксперимент"]),
    ("машины", ["машин", "авто"]), ("рисование", ["рисун", "рисов"]),
    ("майнкрафт", ["майнкрафт", "minecraft"]),
    ("шутки", ["шутк", "анекдот"]), ("футбол", ["футбол", "футбольн"]),
]

PHRASE_TO_TOPIC = [
    ("как твои дела", "дела"), ("как дела", "дела"), ("что нового", "дела"),
    ("расскажи про войну", "война"), ("расскажи про космос", "космос"),
    ("люблю играть", "игра"), ("люблю игры", "игра"), ("люблю музыку", "музыка"),
    ("смотрю фильм", "фильм"), ("люблю футбол", "футбол"),
]

mood_responses = {
    "плохо": ["Жаль слышать... Что случилось?", "Мне жаль. Я слушаю — выговорись."],
    "нормально": ["Нормально — уже неплохо! Что приятного было?", "Без катастроф — это хорошо. Чем занимался?"],
    "норм": ["Норм — сойдёт! Что хорошего за день?", "Понял. Есть повод порадоваться?"],
    "хорошо": ["Рад за тебя! Что порадовало?", "Класс! Расскажи подробнее."],
    "отлично": ["Круто! Что хорошего произошло?", "Супер настроение! Поделись."],
    "супер": ["Супер! Расскажи, что случилось!", "Вот это настрой!"],
    "ужасно": ["Жаль... Хочешь рассказать?", "Бывает тяжело. Я здесь."],
}

CONTINUE_HINTS = {
    "космос": "Могу рассказать про планеты, Луну или чёрные дыры — что выберешь?",
    "игра": "Хочешь поговорить про жанры, любимую игру или онлайн?",
    "война": "Уточни — техника, сражения или причины?",
    "школа": "Про уроки, друзей или оценки?",
}


def format_pretty_datetime(dt):
    return f"{dt.day} {MONTHS_RU[dt.month - 1]} {dt.year}, {dt.strftime('%H:%M')}"


def format_duration(start, end):
    mins = int((end - start).total_seconds() // 60)
    if mins < 1:
        return "меньше минуты"
    if mins == 1:
        return "1 минута"
    if mins < 5:
        return f"{mins} минуты"
    return f"{mins} минут"


def normalize_entry(item, fallback_date=""):
    if "datetime" in item:
        return item
    date_part = fallback_date or datetime.now().strftime("%Y-%m-%d")
    return {
        "datetime": f"{date_part} {item.get('time', '00:00')}",
        "user": item.get("user", ""),
        "bot": item.get("bot", ""),
        "topic": item.get("topic"),
    }


def load_history():
    global name, mood_responses_count, history, parrot_blocks, last_topic
    if TEST_MODE or not HISTORY_FILE.exists():
        return
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            data = json.load(f)
        name = data.get("name")
        mood_responses_count = data.get("mood_responses_count", 0)
        parrot_blocks = data.get("parrot_blocks", 0)
        last_topic = data.get("last_topic")
        fallback = (data.get("last_chat") or "")[:10]
        history = [normalize_entry(item, fallback) for item in data.get("history", [])]
    except (json.JSONDecodeError, OSError):
        history = []


def save_txt_log():
    if TEST_MODE:
        return
    lines = [
        "=" * 55,
        "  ChatGR v0.2.5 — журнал разговора",
        f"  Обновлено: {format_pretty_datetime(datetime.now())}",
        f"  Пользователь: {name or 'неизвестен'}",
        f"  Последняя тема: {TOPIC_NAMES.get(last_topic, last_topic or '—')}",
        "=" * 55,
        "",
    ]
    for item in history[-100:]:
        try:
            dt = datetime.strptime(item["datetime"], "%Y-%m-%d %H:%M")
            pretty = format_pretty_datetime(dt)
        except (ValueError, KeyError):
            pretty = item.get("datetime", "?")
        topic = item.get("topic")
        tag = f"  [тема: {TOPIC_NAMES.get(topic, topic)}]" if topic else ""
        lines += [
            "-" * 55,
            f"  {pretty}{tag}",
            "-" * 55,
            f"Ты:  {item['user']}",
            f"Бот: {item['bot']}",
            "",
        ]
    try:
        HISTORY_TXT.write_text("\n".join(lines), encoding="utf-8")
    except OSError:
        pass


def save_stats_file():
    if TEST_MODE:
        return
    all_topics = {h["topic"] for h in history if h.get("topic")}
    lines = [
        "=" * 55,
        "  ChatGR v0.2.5 — статистика",
        f"  Обновлено: {format_pretty_datetime(datetime.now())}",
        "=" * 55,
        "",
        f"Пользователь: {name or 'неизвестен'}",
        f"Всего сообщений в истории: {len(history)}",
        f"Ответов на настроение (всего): {mood_responses_count}",
        f"Защита от попугаев (всего): {parrot_blocks}",
        f"Уникальных тем за всё время: {len(all_topics)}",
        f"Последняя тема: {TOPIC_NAMES.get(last_topic, last_topic or '—')}",
        "",
        "── Текущая сессия ──",
        f"Сообщений: {session_messages}",
        f"Длительность: {format_duration(session_start, datetime.now())}",
        f"Тем в сессии: {len(session_topics)}",
        f"Темы сессии: {', '.join(TOPIC_NAMES.get(t, t) for t in sorted(session_topics)) or '—'}",
        "",
        "Файлы: chat_history.json, chat_history.txt",
    ]
    try:
        STATS_FILE.write_text("\n".join(lines), encoding="utf-8")
    except OSError:
        pass


def save_history():
    if TEST_MODE:
        return
    data = {
        "version": "0.2.5",
        "name": name,
        "last_topic": last_topic,
        "total_messages": len(history),
        "mood_responses_count": mood_responses_count,
        "parrot_blocks": parrot_blocks,
        "last_chat": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "history": history[-100:],
    }
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        save_txt_log()
        save_stats_file()
    except OSError:
        pass


def add_message(user_text, bot_text, topic=None):
    history.append({
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "user": user_text,
        "bot": bot_text,
        "topic": topic,
    })


def pick_response(key, pool):
    options = pool[key]
    last = LAST_BOT_ANSWERS.get(key)
    available = [o for o in options if o != last] or options
    choice = random.choice(available)
    LAST_BOT_ANSWERS[key] = choice
    return choice


def set_topic(topic):
    global last_topic
    if topic and topic in responses:
        last_topic = topic
        session_topics.add(topic)


def is_parrot(user_input):
    if not user_input:
        return False
    if user_input in ("пока", "выход", "статистика", "история", "помощь"):
        return False
    recent = RECENT_USER_MSGS[-PARROT_LIMIT:]
    return len(recent) >= PARROT_LIMIT and all(m == user_input for m in recent)


def track_user_message(user_input):
    RECENT_USER_MSGS.append(user_input)
    if len(RECENT_USER_MSGS) > 10:
        RECENT_USER_MSGS.pop(0)


def bot_reply(text, user_text="", use_name=False, topic=None):
    if use_name and name and name.lower() not in text.lower() and random.random() < 0.25:
        text = f"{name}, {text[0].lower()}{text[1:]}" if text else text
    print("Бот:", text)
    if user_text:
        add_message(user_text, text, topic=topic)
        save_history()
    return text


def words_match_root(words, root):
    return any(word.startswith(root) for word in words)


def find_topic(user_input, words):
    age_hints = (
        "когда ты родился", "когда родился", "когда ты появился",
        "когда появился", "когда создан", "сколько тебе лет",
    )
    if ("сколько" in words and "лет" in words) or any(h in user_input for h in age_hints):
        return "возраст"
    for phrase, topic in sorted(PHRASE_TO_TOPIC, key=lambda x: len(x[0]), reverse=True):
        if phrase in user_input:
            return topic
    for topic, roots in topic_roots:
        for root in roots:
            if words_match_root(words, root):
                return topic
    return None


def find_mood(words):
    for mood in sorted(mood_responses, key=len, reverse=True):
        if mood in words:
            return mood
    return None


def wants_continue(user_input, words):
    return any(p in user_input for p in CONTINUE_PHRASES) or user_input in ("а", "ну", "и")


def reply_continue(user_input):
    hint = CONTINUE_HINTS.get(last_topic, "Расскажи, что именно тебя интересует в этой теме?")
    extra = pick_response(last_topic, responses)
    return bot_reply(f"Продолжаем про {TOPIC_NAMES.get(last_topic, last_topic)}. {extra}\n{hint}", user_input, topic=last_topic)


def build_help_text():
    lines = ["Я ChatGR v0.2.5 — темы по разделам:", ""]
    total = 0
    for group, keys in TOPIC_GROUPS.items():
        names = [TOPIC_NAMES.get(k, k) for k in keys]
        total += len(names)
        lines.append(f"  {group}: {', '.join(names)}")
    lines += [
        "",
        "Команды:",
        "  статистика — цифры + файл stats.txt",
        "  история — последние 10 сообщений",
        "  тема — о чём говорили последним",
        "  помощь — этот список",
        "  сброс имени / очистить историю",
        "  пока — выход",
        "",
        f"Всего тем: {total}. Память: бот помнит последнюю тему — пиши «ещё» или «продолжи».",
    ]
    return "\n".join(lines)


def build_stats_text():
    return (
        f"── Статистика ChatGR v0.2.5 ──\n\n"
        f"За эту сессию:\n"
        f"  Сообщений: {session_messages}\n"
        f"  Длительность: {format_duration(session_start, datetime.now())}\n"
        f"  Тем обсуждено: {len(session_topics)}\n"
        f"  Темы: {', '.join(TOPIC_NAMES.get(t, t) for t in sorted(session_topics)) or '—'}\n\n"
        f"Всего в истории:\n"
        f"  Сообщений: {len(history)}\n"
        f"  Настроение: {mood_responses_count} ответов\n"
        f"  Попугаи заблокированы: {parrot_blocks} раз\n"
        f"  Последняя тема: {TOPIC_NAMES.get(last_topic, last_topic or '—')}\n\n"
        f"{'Тебя зовут ' + name if name else 'Имя не знаю.'}\n\n"
        f"Подробности сохранены в stats.txt"
    )


def show_recent_history(user_input="история"):
    recent = history[-10:]
    if not recent:
        bot_reply("История пуста — начнём с чистого листа!", user_input)
        return
    lines = [f"Последние {len(recent)} сообщений:", ""]
    for item in recent:
        try:
            dt = datetime.strptime(item["datetime"], "%Y-%m-%d %H:%M")
            pretty = format_pretty_datetime(dt)
        except (ValueError, KeyError):
            pretty = item.get("datetime", "?")
        tag = ""
        if item.get("topic"):
            tag = f" [{TOPIC_NAMES.get(item['topic'], item['topic'])}]"
        lines += [f"[{pretty}]{tag}", f"  Ты:  {item['user']}", f"  Бот: {item['bot']}", ""]
    bot_reply("\n".join(lines).strip(), user_input)


# === СТАРТ ===
load_history()
if not TEST_MODE:
    save_txt_log()
    save_stats_file()

print("=== ChatGR v0.2.5 ===")
print("Команды: статистика | история | тема | помощь | пока")
print("Память: напиши «ещё» или «продолжи» — бот вспомнит тему\n")

if name:
    greet = f"С возвращением, {name}!"
    if last_topic:
        greet += f" В прошлый раз говорили про {TOPIC_NAMES.get(last_topic, last_topic)}."
    print(f"Бот: {greet}\n")

while True:
    user_input = input("Ты: ").lower().strip()
    session_messages += 1
    words = user_input.split()
    track_user_message(user_input)

    if not user_input:
        bot_reply("Ты ничего не написал. Напиши что-нибудь!", user_input)
        continue

    if is_parrot(user_input):
        parrot_blocks += 1
        bot_reply(random.choice(PARROT_REPLIES), user_input)
        continue

    if "пока" in user_input or "выход" in user_input:
        bot_reply(f"До встречи{', ' + name if name else ''}! 👋", user_input)
        break

    if "статистика" in user_input:
        bot_reply(build_stats_text(), user_input)
        continue

    if user_input in ("история", "моя история", "покажи историю"):
        show_recent_history(user_input)
        continue

    if user_input in ("тема", "какая тема", "о чём мы говорили"):
        if last_topic:
            bot_reply(f"Последняя тема: {TOPIC_NAMES.get(last_topic, last_topic)}. Напиши «продолжи» — поговорим ещё.", user_input)
        else:
            bot_reply("Пока нет последней темы. Начни разговор — например, «люблю космос».", user_input)
        continue

    if user_input in ("помощь", "команды", "что ты умеешь", "темы"):
        bot_reply(build_help_text(), user_input)
        continue

    if user_input in ("очистить историю", "сброс истории"):
        history.clear()
        RECENT_USER_MSGS.clear()
        LAST_BOT_ANSWERS.clear()
        session_topics.clear()
        bot_reply("История очищена!", user_input)
        continue

    if user_input in ("сброс имени", "забудь имя"):
        name = None
        bot_reply("Забыл имя. Напиши «меня зовут ...»", user_input)
        continue

    if "меня зовут" in user_input:
        rest = user_input.split("меня зовут", 1)[1].strip(" .,!?")
        if rest:
            name = rest.split()[0].capitalize()
            bot_reply(f"Приятно познакомиться, {name}!", user_input)
        continue

    if any(p in user_input for p in ("как тебя зовут", "тебя зовут", "твоё имя")):
        if name:
            bot_reply(f"Я ChatGR. Тебя зовут {name}!", user_input)
        else:
            bot_reply(pick_response("имя", responses), user_input)
        continue

    if name and any(p in user_input for p in ("как меня зовут", "моё имя", "помнишь меня")):
        bot_reply(f"Тебя зовут {name}!", user_input)
        continue

    if wants_continue(user_input, words) and last_topic:
        reply_continue(user_input)
        continue

    found = False
    mood = find_mood(words)
    if mood:
        bot_reply(pick_response(mood, mood_responses), user_input, topic="настроение")
        mood_responses_count += 1
        found = True

    if not found:
        topic = find_topic(user_input, words)
        if topic:
            set_topic(topic)
            bot_reply(pick_response(topic, responses), user_input, use_name=True, topic=topic)
            found = True

    if not found:
        if last_topic:
            bot_reply(
                f"Не совсем понял. Мы говорили про {TOPIC_NAMES.get(last_topic, last_topic)} — "
                f"напиши «продолжи» или «помощь».",
                user_input,
            )
        else:
            bot_reply("Хм, интересно! Расскажи подробнее или напиши «помощь».", user_input)
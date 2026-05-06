import random
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TELEGRAM_TOKEN = "8083995156:AAH7y7eE6FMqBcR9lt7yOTSWMVIC3o1RkDE"

# Простая память в словаре:
# user_data_store[user_id] = {"name": "...", "game_number": 5, "in_game": True}
user_data_store = {}

JOKES = [
    "Почему программист не любит природу? Слишком много багов.",
    "— Ты где? — В процессе отладки жизни.",
    "Программист просыпается и думает: if alive: coffee().",
    "Бот тоже человек... почти.",
]

FACTS = [
    "У осьминога три сердца.",
    "Мёд может не портиться очень долго.",
    "Бананы — это ягоды, а клубника — нет.",
    "У кошек уши могут двигаться независимо друг от друга.",
]

COMMON_REPLIES = [
    "интересно",
    "расскажи ещё",
    "я тебя слушаю",
    "понятно",
    "любопытно",
    "можно подробнее?",
    "звучит важно",
]

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["Привет", "Как дела"],
        ["Шутка", "Факт"],
        ["Игра", "Кто я?"],
        ["Помощь"],
    ],
    resize_keyboard=True,
)


def get_user_profile(user_id: int) -> dict:
    if user_id not in user_data_store:
        user_data_store[user_id] = {
            "name": None,
            "in_game": False,
            "game_number": None,
        }
    return user_data_store[user_id]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет. Я улучшенный бесплатный бот.\n"
        "Могу запомнить твоё имя, шутить, рассказывать факты и играть.\n"
        "Нажимай кнопки внизу или пиши сообщения.",
        reply_markup=MAIN_KEYBOARD,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Команды:\n"
        "/start — запуск\n"
        "/help — помощь\n"
        "/joke — шутка\n"
        "/fact — факт\n"
        "/game — игра 'угадай число'\n"
        "/whoami — как тебя зовут по моей памяти\n\n"
        "Также можешь писать:\n"
        "меня зовут Аня\n"
        "как дела\n"
        "привет\n"
        "шутка\n"
        "факт"
    )


async def joke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(JOKES))


async def fact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(FACTS))


async def whoami_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    if profile["name"]:
        await update.message.reply_text(f"Тебя зовут {profile['name']}.")
    else:
        await update.message.reply_text("Я пока не знаю твоё имя. Напиши: меня зовут ...")


async def game_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    profile["in_game"] = True
    profile["game_number"] = random.randint(1, 10)

    await update.message.reply_text(
        "Я загадал число от 1 до 10. Попробуй угадать."
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)
    text = update.message.text.strip()
    lower_text = text.lower()

    # 1. Сохранение имени
    if lower_text.startswith("меня зовут "):
        name = text[11:].strip()
        if name:
            profile["name"] = name
            await update.message.reply_text(f"Запомнила. Тебя зовут {name}.")
        else:
            await update.message.reply_text("После фразы 'меня зовут' напиши имя.")
        return

    # 2. Игра
    if profile["in_game"]:
        if lower_text.isdigit():
            guess = int(lower_text)
            secret = profile["game_number"]

            if guess == secret:
                profile["in_game"] = False
                profile["game_number"] = None
                await update.message.reply_text("Угадал(а)! Хочешь ещё раз — нажми 'Игра' или /game")
            elif guess < secret:
                await update.message.reply_text("Нет, моё число больше.")
            else:
                await update.message.reply_text("Нет, моё число меньше.")
            return
        else:
            await update.message.reply_text("Во время игры напиши число от 1 до 10.")
            return

    # 3. Кнопки и фразы
    if lower_text in ["привет", "здравствуй", "здарова"]:
        name_part = f", {profile['name']}" if profile["name"] else ""
        await update.message.reply_text(
            random.choice([
                f"Привет{name_part}!",
                f"Ну привет{name_part}.",
                f"Рада тебя видеть{name_part}.",
            ])
        )
        return

    if lower_text == "как дела":
        await update.message.reply_text(
            random.choice([
                "Хорошо.",
                "Неплохо.",
                "Бот на месте, значит всё нормально.",
                "Отлично, спасибо.",
            ])
        )
        return

    if lower_text in ["шутка", "/joke"]:
        await update.message.reply_text(random.choice(JOKES))
        return

    if lower_text in ["факт", "/fact"]:
        await update.message.reply_text(random.choice(FACTS))
        return

    if lower_text in ["игра", "/game"]:
        profile["in_game"] = True
        profile["game_number"] = random.randint(1, 10)
        await update.message.reply_text("Я загадал число от 1 до 10. Угадывай.")
        return

    if lower_text in ["кто я?", "кто я", "/whoami"]:
        if profile["name"]:
            await update.message.reply_text(f"Ты {profile['name']}.")
        else:
            await update.message.reply_text("Я пока не знаю. Напиши: меня зовут ...")
        return

    if lower_text in ["помощь", "help", "/help"]:
        await help_command(update, context)
        return

    if "люблю" in lower_text:
        await update.message.reply_text("Это мило.")
        return

    if "бот" in lower_text:
        await update.message.reply_text("Да, это я.")
        return

    if "пока" in lower_text:
        await update.message.reply_text("Пока. Возвращайся.")
        return

    # 4. Ответ по умолчанию
    await update.message.reply_text(random.choice(COMMON_REPLIES))


def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("joke", joke_command))
    app.add_handler(CommandHandler("fact", fact_command))
    app.add_handler(CommandHandler("game", game_command))
    app.add_handler(CommandHandler("whoami", whoami_command))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
import json
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

TELEGRAM_TOKEN = "8602929622:AAHSAY5VhyCH4yoWkwp7vEXFvIkwO16GlLA"
DATA_FILE = "health_data.json"

(
    MENU,
    PROFILE_WEIGHT,
    PROFILE_HEIGHT,
    PROFILE_AGE,
    PROFILE_SEX,
    GOAL_CHOOSE,
    ACTIVITY_CHOOSE,
    WATER_ADD,
) = range(8)

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["💧 Вода", "🍽 Питание"],
        ["📊 Мой день", "👤 Профиль"],
    ],
    resize_keyboard=True,
)

SEX_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["👨 Мужчина", "👩 Женщина"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)

GOAL_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["📉 Похудение", "⚖️ Поддержание"],
        ["📈 Набор"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)

ACTIVITY_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["🛋 Низкая", "🚶 Средняя"],
        ["🏃 Высокая"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)

CANCEL_KEYBOARD = ReplyKeyboardMarkup(
    [["🏠 В меню"]],
    resize_keyboard=True,
)
WATER_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["🥤 Добавить воду", "💧 Моя норма"],
        ["⏰ Напоминания", "🧹 Сбросить воду"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)

FOOD_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["🔥 Калории и БЖУ", "🎯 Цель"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)

PROFILE_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["📋 Мой профиль", "✏️ Изменить профиль"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)
WATER_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["🥤 Добавить воду", "💧 Моя норма"],
        ["⏰ Напоминания", "🧹 Сбросить воду"],
        ["🏠 В меню"],
    ],
    resize_keyboard=True,
)


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


user_store = load_data()


def get_user_profile(user_id: int):
    user_id = str(user_id)

    if user_id not in user_store:
        user_store[user_id] = {
            "weight": None,
            "height": None,
            "age": None,
            "sex": None,
            "goal": None,
            "activity": None,
            "water_total_ml": 0,
        }
        save_data(user_store)

    return user_store[user_id]


def calculate_water(weight):
    water_min = weight * 30
    water_max = weight * 35
    return water_min, water_max


def calculate_calories_and_bju(profile):
    weight = profile["weight"]
    height = profile["height"]
    age = profile["age"]
    sex = profile["sex"]
    activity = profile["activity"]
    goal = profile["goal"]

    if sex == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    if activity == "low":
        factor = 1.2
        activity_name = "низкая"
    elif activity == "medium":
        factor = 1.55
        activity_name = "средняя"
    else:
        factor = 1.9
        activity_name = "высокая"

    calories = bmr * factor

    if goal == "lose":
        calories -= 300
        goal_name = "похудение"
    elif goal == "gain":
        calories += 300
        goal_name = "набор массы"
    else:
        goal_name = "поддержание"

    proteins_g = weight * 1.8
    fats_g = weight * 0.9
    proteins_kcal = proteins_g * 4
    fats_kcal = fats_g * 9
    carbs_kcal = calories - proteins_kcal - fats_kcal
    carbs_g = carbs_kcal / 4

    return {
        "calories": calories,
        "proteins_g": proteins_g,
        "fats_g": fats_g,
        "carbs_g": carbs_g,
        "activity_name": activity_name,
        "goal_name": goal_name,
    }


def profile_is_complete(profile):
    return all(
        [
            profile["weight"] is not None,
            profile["height"] is not None,
            profile["age"] is not None,
            profile["sex"] is not None,
        ]
    )


def sex_to_text(sex_value):
    if sex_value == "male":
        return "мужчина"
    if sex_value == "female":
        return "женщина"
    return "—"


def goal_to_text(goal_value):
    if goal_value == "lose":
        return "похудение"
    if goal_value == "maintain":
        return "поддержание"
    if goal_value == "gain":
        return "набор массы"
    return "—"


def activity_to_text(activity_value):
    if activity_value == "low":
        return "низкая"
    if activity_value == "medium":
        return "средняя"
    if activity_value == "high":
        return "высокая"
    return "—"


async def show_main_menu(update: Update, text: str):
    await update.message.reply_text(text, reply_markup=MAIN_KEYBOARD)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_main_menu(
        update,
        "🌿 *Добро пожаловать в FitBalance Bot*\n\n"
        "Я помогу тебе:\n"
        "• сохранить профиль\n"
        "• рассчитать калории и БЖУ\n"
        "• отслеживать воду\n\n"
        "Выбери нужный раздел на кнопках ниже.",
    )
    return MENU


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_main_menu(
        update,
        "❓ *Помощь*\n\n"
        "Доступные разделы:\n"
        "👤 Профиль — ввод веса, роста, возраста и пола\n"
        "🎯 Цель — похудение, поддержание или набор\n"
        "🔥 Калории и БЖУ — расчёт суточной нормы\n"
        "💧 Вода — норма воды и текущий прогресс\n"
        "🥤 Добавить воду — добавить выпитую воду\n\n"
        "Команды:\n"
        "/start — открыть меню\n"
        "/help — помощь",
    )
    return MENU


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    if text == "👤 профиль":
        await update.message.reply_text(
            "👤 Раздел профиля\n\n"
            "Здесь можно посмотреть или изменить данные.",
            reply_markup=PROFILE_KEYBOARD,
        )
        return MENU
    if text == "✏️ изменить профиль":
        await update.message.reply_text(
            "👤 Заполнение профиля\n\n"
            "Введи свой вес в килограммах.\n"
            "Например: 70",
            reply_markup=CANCEL_KEYBOARD,
        )
        return PROFILE_WEIGHT

    if text == "📋 мой профиль":
        await show_main_menu(
            update,
            f"📋 *Твой профиль*\n\n"
            f"Вес: {profile['weight'] if profile['weight'] is not None else '—'} кг\n"
            f"Рост: {profile['height'] if profile['height'] is not None else '—'} см\n"
            f"Возраст: {profile['age'] if profile['age'] is not None else '—'}\n"
            f"Пол: {sex_to_text(profile['sex'])}\n"
            f"Цель: {goal_to_text(profile['goal'])}\n"
            f"Активность: {activity_to_text(profile['activity'])}\n"
            f"Вода сегодня: {profile['water_total_ml']} мл",
        )
        return MENU

    if text == "🎯 цель":
        if not profile_is_complete(profile):
            await show_main_menu(
                update,
                "⚠️ Сначала заполни профиль, чтобы я могла корректно рассчитать цель.",
            )
            return MENU

        await update.message.reply_text(
            "🎯 *Выбери цель*",
            reply_markup=GOAL_KEYBOARD,
        )
        return GOAL_CHOOSE

    if text == "🔥 калории и бжу":
        if not profile_is_complete(profile):
            await show_main_menu(
                update,
                "⚠️ Сначала заполни профиль.",
            )
            return MENU

        if profile["goal"] is None:
            await show_main_menu(
                update,
                "⚠️ Сначала выбери цель в разделе «🎯 Цель».",
            )
            return MENU

        if profile["activity"] is None:
            await show_main_menu(
                update,
                "⚠️ Сначала укажи активность в разделе «🎯 Цель».",
            )
            return MENU

        result = calculate_calories_and_bju(profile)

        await show_main_menu(
            update,
            f"🔥 *Твои калории и БЖУ*\n\n"
            f"Цель: {result['goal_name']}\n"
            f"Активность: {result['activity_name']}\n\n"
            f"Калории: {result['calories']:.0f} ккал/день\n\n"
            f"БЖУ:\n"
            f"• Белки: {result['proteins_g']:.0f} г\n"
            f"• Жиры: {result['fats_g']:.0f} г\n"
            f"• Углеводы: {result['carbs_g']:.0f} г",
        )
        return MENU

    if text == "💧 вода":
        await update.message.reply_text(
            "💧 Раздел воды\n\n"
            "Здесь можно добавить воду, посмотреть норму, включить напоминания или сбросить счётчик.",
            reply_markup=WATER_KEYBOARD,
        )
        return MENU
    
    if text == "🍽 питание":
        await update.message.reply_text(
            "🍽 Раздел питания\n\n"
            "Здесь можно рассчитать калории и БЖУ или выбрать цель.",
            reply_markup=FOOD_KEYBOARD,
        )
        return MENU
    
    if text == "💧 моя норма":
        if profile["weight"] is None:
            await show_main_menu(
                update,
                "⚠️ Сначала заполни профиль.",
            )
            return MENU

        water_min, water_max = calculate_water(profile["weight"])
        percent = 0

        if water_max > 0:
            percent = min(100, int(profile["water_total_ml"] / water_max * 100))

        await update.message.reply_text(
            f"💧 Твоя вода на сегодня\n\n"
            f"Норма: {water_min:.0f}–{water_max:.0f} мл\n"
            f"Выпито: {profile['water_total_ml']} мл\n"
            f"Прогресс: {percent}%",
            reply_markup=WATER_KEYBOARD,
        )
        return MENU
    if text == "🥤 добавить воду":
        if profile["weight"] is None:
            await show_main_menu(
                update,
                "⚠️ Сначала заполни профиль.",
            )
            return MENU

        await update.message.reply_text(
            "🥤 Сколько мл воды ты выпила?\n\n"
            "Например: 250",
            reply_markup=CANCEL_KEYBOARD,
        )
        return WATER_ADD

        water_min, water_max = calculate_water(profile["weight"])
        percent = 0
        if water_max > 0:
            percent = min(100, int(profile["water_total_ml"] / water_max * 100))

        await show_main_menu(
            update,
            f"💧 *Твоя вода на сегодня*\n\n"
            f"Норма: {water_min:.0f}–{water_max:.0f} мл\n"
            f"Это примерно: {water_min / 1000:.1f}–{water_max / 1000:.1f} л\n\n"
            f"Уже выпито: {profile['water_total_ml']} мл\n"
            f"Прогресс: {percent}%",
        )
        return MENU

    if text == "🥤 добавить воду":
        if profile["weight"] is None:
            await show_main_menu(
                update,
                "⚠️ Сначала заполни профиль.",
            )
            return MENU

        await update.message.reply_text(
            "🥤 *Добавление воды*\n\n"
            "Введи количество в миллилитрах.\n"
            "Например: `250`",
            reply_markup=CANCEL_KEYBOARD,
        )
        return WATER_ADD

    if text == "⏰ напоминания":
        reminder_keyboard = ReplyKeyboardMarkup(
            [
                ["Каждые 2 часа"],
                ["Каждые 3 часа"],
                ["Отключить напоминания"],
                ["🏠 В меню"],
            ],
            resize_keyboard=True,
        )

        await update.message.reply_text(
            "⏰ Выбери частоту напоминаний о воде:",
            reply_markup=reminder_keyboard,
        )
        return MENU

    if text == "🧹 сбросить воду":
        profile["water_total_ml"] = 0
        save_data(user_store)

        await update.message.reply_text(
            "🧹 Счётчик воды сброшен. Можно начать новый день.",
            reply_markup=WATER_KEYBOARD,
        )
        return MENU
    
    if text == "❓ помощь":
        return await help_command(update, context)

    if text == "🏠 в меню":
        return await start(update, context)
    if text == "📊 мой день":
        water_text = "Профиль ещё не заполнен"

        if profile["weight"] is not None:
            water_min, water_max = calculate_water(profile["weight"])
            percent = 0

            if water_max > 0:
                percent = min(100, int(profile["water_total_ml"] / water_max * 100))

            water_text = (
                f"💧 Вода: {profile['water_total_ml']} / {water_max:.0f} мл\n"
                f"Прогресс: {percent}%"
            )

        await show_main_menu(
            update,
            f"📊 Мой день\n\n"
            f"{water_text}\n\n"
            f"🎯 Цель: {goal_to_text(profile['goal'])}\n"
            f"Активность: {activity_to_text(profile['activity'])}",
        )
        return MENU
    if text == "⚙️ настройки":
        await show_main_menu(
            update,
            "⚙️ Настройки\n\n"
            "Пока здесь можно открыть профиль и помощь.\n\n"
            "Для изменения данных нажми «👤 Профиль».",
        )
        return MENU

    if text == "каждые 2 часа":
        current_jobs = context.job_queue.get_jobs_by_name(
            str(update.effective_chat.id)
        )

        for job in current_jobs:
            job.schedule_removal()

        context.job_queue.run_repeating(
            send_water_reminder,
            interval=7200,
            first=10,
            chat_id=update.effective_chat.id,
            name=str(update.effective_chat.id),
        )

        await show_main_menu(
            update,
            "⏰ Напоминания каждые 2 часа включены.",
        )
        return MENU

    if text == "каждые 3 часа":
        current_jobs = context.job_queue.get_jobs_by_name(
            str(update.effective_chat.id)
        )

        for job in current_jobs:
            job.schedule_removal()

        context.job_queue.run_repeating(
            send_water_reminder,
            interval=10800,
            first=10,
            chat_id=update.effective_chat.id,
            name=str(update.effective_chat.id),
        )

        await show_main_menu(
            update,
            "⏰ Напоминания каждые 3 часа включены.",
        )
        return MENU

    if text == "отключить напоминания":
        current_jobs = context.job_queue.get_jobs_by_name(
            str(update.effective_chat.id)
        )

        for job in current_jobs:
            job.schedule_removal()

        await show_main_menu(
            update,
            "❌ Напоминания отключены.",
        )
        return MENU
        current_jobs = context.job_queue.get_jobs_by_name(
            str(update.effective_chat.id)
        )

        for job in current_jobs:
            job.schedule_removal()

        await show_main_menu(
            update,
            "❌ Напоминания отключены.",
        )
        return MENU

    await show_main_menu(
        update,
        "Пожалуйста, выбери одну из кнопок меню ниже.",
    )
    return MENU

async def profile_weight(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if text.lower() == "🏠 в меню":
        return await start(update, context)

    try:
        weight = float(text.replace(",", "."))
        if weight <= 0:
            raise ValueError

        context.user_data["temp_weight"] = weight
        await update.message.reply_text(
            "📏 Теперь введи рост в сантиметрах.\n"
            "Например: `170`",
            reply_markup=CANCEL_KEYBOARD,
        )
        return PROFILE_HEIGHT
    except ValueError:
        await update.message.reply_text("Нужно ввести число. Например: `70`")
        return PROFILE_WEIGHT


async def profile_height(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if text.lower() == "🏠 в меню":
        return await start(update, context)

    try:
        height = float(text.replace(",", "."))
        if height <= 0:
            raise ValueError

        context.user_data["temp_height"] = height
        await update.message.reply_text(
            "🎂 Теперь введи возраст.\n"
            "Например: `25`",
            reply_markup=CANCEL_KEYBOARD,
        )
        return PROFILE_AGE
    except ValueError:
        await update.message.reply_text("Нужно ввести число. Например: `170`")
        return PROFILE_HEIGHT


async def profile_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if text.lower() == "🏠 в меню":
        return await start(update, context)

    try:
        age = int(text)
        if age <= 0:
            raise ValueError

        context.user_data["temp_age"] = age
        await update.message.reply_text(
            "⚧ Выбери пол:",
            reply_markup=SEX_KEYBOARD,
        )
        return PROFILE_SEX
    except ValueError:
        await update.message.reply_text("Нужно ввести возраст числом. Например: `25`")
        return PROFILE_AGE


async def profile_sex(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    if text == "🏠 в меню":
        return await start(update, context)

    if text == "👨 мужчина":
        sex_value = "male"
    elif text == "👩 женщина":
        sex_value = "female"
    else:
        await update.message.reply_text("Нажми кнопку: 👨 Мужчина или 👩 Женщина")
        return PROFILE_SEX

    profile["weight"] = context.user_data["temp_weight"]
    profile["height"] = context.user_data["temp_height"]
    profile["age"] = context.user_data["temp_age"]
    profile["sex"] = sex_value

    save_data(user_store)

    await update.message.reply_text(
        "✅ Профиль сохранён.\n\n"
        "Теперь выбери цель:",
        reply_markup=GOAL_KEYBOARD,
    )
    return GOAL_CHOOSE


async def goal_choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    if text == "🏠 в меню":
        return await start(update, context)

    if text == "📉 похудение":
        profile["goal"] = "lose"
    elif text == "⚖️ поддержание":
        profile["goal"] = "maintain"
    elif text == "📈 набор":
        profile["goal"] = "gain"
    else:
        await update.message.reply_text("Нажми кнопку с нужной целью.")
        return GOAL_CHOOSE

    save_data(user_store)

    await update.message.reply_text(
        "🏃 Теперь выбери уровень активности:",
        reply_markup=ACTIVITY_KEYBOARD,
    )
    return ACTIVITY_CHOOSE


async def activity_choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    if text == "🏠 в меню":
        return await start(update, context)

    if text == "🛋 низкая":
        profile["activity"] = "low"
    elif text == "🚶 средняя":
        profile["activity"] = "medium"
    elif text == "🏃 высокая":
        profile["activity"] = "high"
    else:
        await update.message.reply_text("Нажми кнопку с уровнем активности.")
        return ACTIVITY_CHOOSE

    save_data(user_store)

    await show_main_menu(
        update,
        "✅ Цель и активность сохранены.\nТеперь можно открыть раздел «🔥 Калории и БЖУ».",
    )
    return MENU


async def water_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    user_id = update.effective_user.id
    profile = get_user_profile(user_id)

    if text.lower() == "🏠 в меню":
        return await start(update, context)

    try:
        amount = int(text)

        if amount <= 0:
            raise ValueError

        profile["water_total_ml"] += amount
        save_data(user_store)

        water_min, water_max = calculate_water(profile["weight"])
        percent = 0

        if water_max > 0:
            percent = min(100, int(profile["water_total_ml"] / water_max * 100))

        await update.message.reply_text(
            f"🥤 Добавлено: {amount} мл\n\n"
            f"Сегодня выпито: {profile['water_total_ml']} мл\n"
            f"Норма: {water_min:.0f}–{water_max:.0f} мл\n"
            f"Прогресс: {percent}%",
            reply_markup=WATER_KEYBOARD,
        )
        return MENU

    except ValueError:
        await update.message.reply_text(
            "Нужно ввести целое число в мл.\nНапример: 250",
            reply_markup=CANCEL_KEYBOARD,
        )
        return WATER_ADD
    

async def send_water_reminder(context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=context.job.chat_id,
        text="💧 Пора выпить воду!"
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return await start(update, context)


def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    conv_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        MENU: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, menu),
        ],
        PROFILE_WEIGHT: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, profile_weight),
        ],
        PROFILE_HEIGHT: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, profile_height),
        ],
        PROFILE_AGE: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, profile_age),
        ],
        PROFILE_SEX: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, profile_sex),
        ],
        GOAL_CHOOSE: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, goal_choose),
        ],
        ACTIVITY_CHOOSE: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, activity_choose),
        ],
        WATER_ADD: [
            CommandHandler("start", start),
            MessageHandler(filters.TEXT & ~filters.COMMAND, water_add),
        ],
    },
    fallbacks=[
        CommandHandler("start", start),
        CommandHandler("cancel", cancel),
        CommandHandler("help", help_command),
    ],
    allow_reentry=True,
)
    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("cancel", cancel))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
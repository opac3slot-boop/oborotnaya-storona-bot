
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode


# Токен берётся из переменной окружения BOT_TOKEN
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")


bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()

# Состояние пользователей в памяти:
# completed — количество пройденных ситуаций
# current — номер открытой ситуации
# mode — режим прохождения или просмотра меню
users = {}


# --------------------------------------------------
# ТЕКСТЫ ЧЕТЫРЁХ СИТУАЦИЙ
# --------------------------------------------------

situations = [
    {
        "title": "Ситуация 1. Обманчивая привлекательность",

        "intro": (
            "Тебе обещают эйфорию, лёгкость, свободу от проблем "
            "и ощущения, которых ты никогда раньше не испытывал. "
            "Говорят, что это возможность ненадолго забыть обо всём "
            "плохом и почувствовать себя по-настоящему счастливым. "
            "Кажется, что ты просто получишь удовольствие "
            "и вернёшься к привычной жизни."
        ),

        "reverse": (
            "Эйфория не длится вечно. За ней могут прийти паника, "
            "мучительная тревога, спутанность сознания, галлюцинации "
            "и состояние, при котором ты перестаёшь понимать, "
            "что происходит вокруг.\n\n"
            "Организм может отреагировать тяжёлым отравлением, "
            "судорогами, нарушением сердечного ритма или остановкой "
            "дыхания. Ты не знаешь, как именно вещество подействует "
            "на твой организм, что в нём содержится и какой окажется "
            "реакция.\n\n"
            "Иногда цена нескольких часов мнимого удовольствия — "
            "необратимый вред здоровью или собственная жизнь."
        ),
    },

    {
        "title": "Ситуация 2. Разрушение здоровья",

        "intro": (
            "Ты смотришь на человека, который употребляет наркотики, "
            "и не замечаешь ничего необычного. Он общается, смеётся, "
            "ходит на учёбу, занимается привычными делами. "
            "Кажется, что разговоры о разрушительных последствиях "
            "сильно преувеличены."
        ),

        "reverse": (
            "Последствия не всегда появляются сразу и не всегда "
            "заметны окружающим. Но наркотики способны разрушать "
            "здоровье изнутри: повреждать сердце, печень, почки "
            "и нервную систему, нарушать работу мозга, ухудшать "
            "память и способность концентрироваться.\n\n"
            "Могут развиваться тяжёлые психические расстройства, "
            "хронические заболевания и нарушения работы внутренних "
            "органов. Человек постепенно теряет силы, привычную "
            "активность и возможность жить так, как раньше.\n\n"
            "Некоторые повреждения организма остаются даже после "
            "прекращения употребления."
        ),
    },

    {
        "title": "Ситуация 3. Потеря контроля",

        "intro": (
            "«Я смогу остановиться, когда захочу».\n\n"
            "Ты уверен, что употребление не станет частью твоей жизни. "
            "Сегодня один раз, завтра — ничего. Ты считаешь, что "
            "всегда сможешь принять решение и отказаться."
        ),

        "reverse": (
            "Зависимость постепенно меняет приоритеты человека. "
            "То, что раньше было случайным экспериментом, может "
            "превратиться в навязчивую потребность.\n\n"
            "Желание употребить начинает вытеснять учёбу, работу, "
            "увлечения и отношения с близкими. Человек может тратить "
            "последние деньги на вещество, обманывать родных, "
            "отдаляться от друзей и терять интерес ко всему, "
            "что раньше имело значение.\n\n"
            "Даже когда он осознаёт разрушительность происходящего, "
            "самостоятельно остановиться бывает крайне трудно. "
            "Зависимость — не вопрос силы воли, а серьёзное состояние, "
            "требующее профессиональной помощи."
        ),
    },

    {
        "title": "Ситуация 4. Влияние окружения",

        "intro": (
            "Тебе говорят: «Не бойся, все пробовали», "
            "«Ты что, слабый?», «Ничего страшного не случится».\n\n"
            "Не хочется выглядеть чужим среди знакомых. Ты боишься "
            "насмешек, осуждения или того, что тебя перестанут "
            "принимать в компании."
        ),

        "reverse": (
            "Люди, которые убеждают тебя попробовать наркотики, "
            "не будут жить с последствиями вместо тебя. Они не смогут "
            "принять на себя вред, причинённый твоему здоровью, "
            "не вернут потерянное время и не восстановят разрушенные "
            "отношения.\n\n"
            "Чужое одобрение может оказаться временным, а последствия "
            "твоего решения — долгосрочными. Не позволяй нескольким "
            "минутам давления определять то, каким будет твоё будущее.\n\n"
            "Отказ не делает тебя слабым. Иногда именно способность "
            "сказать «нет» требует настоящей смелости."
        ),
    },
]


# --------------------------------------------------
# ИТОГОВОЕ СООБЩЕНИЕ
# --------------------------------------------------

final_text = (
    "<b>Ты увидел обратную сторону.</b>\n\n"
    "За обещаниями эйфории может скрываться отравление. "
    "За уверенностью в собственном контроле — зависимость. "
    "За желанием быть принятым — решение, последствия которого "
    "придётся переживать тебе, а не тем, кто тебя уговаривал.\n\n"
    "Наркотики не решают проблемы. Они способны создавать новые — "
    "гораздо более тяжёлые.\n\n"
    "Не проверяй на себе то, о чём предупреждает обратная сторона.\n\n"
    "<b>Помни об обратной стороне.</b>"
)


# --------------------------------------------------
# КЛАВИАТУРЫ
# --------------------------------------------------

def start_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Начать",
                    callback_data="start"
                )
            ]
        ]
    )


def reveal_keyboard(number):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Узнать обратную сторону",
                    callback_data=f"reveal:{number}"
                )
            ]
        ]
    )


def next_keyboard(number):
    if number < 4:
        text = "Следующая ситуация"
        callback = f"next:{number}"
    else:
        text = "Перейти к итогу"
        callback = "finish"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=text,
                    callback_data=callback
                )
            ]
        ]
    )


def menu_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Ситуация 1",
                    callback_data="open:1"
                ),
                InlineKeyboardButton(
                    text="Ситуация 2",
                    callback_data="open:2"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Ситуация 3",
                    callback_data="open:3"
                ),
                InlineKeyboardButton(
                    text="Ситуация 4",
                    callback_data="open:4"
                )
            ]
        ]
    )


def contacts_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Сайт Детского телефона доверия",
                    url="https://childhelpline.ru/"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Сайт психологической помощи МЧС",
                    url="https://psi.mchs.gov.ru/"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Вернуться к ситуациям",
                    callback_data="menu"
                )
            ]
        ]
    )


# --------------------------------------------------
# ПОКАЗ СИТУАЦИИ
# --------------------------------------------------

async def show_situation(message, number):
    situation = situations[number - 1]

    text = (
        f"<b>{situation['title']}</b>\n\n"
        f"{situation['intro']}"
    )

    await message.edit_text(
        text,
        reply_markup=reveal_keyboard(number)
    )


# --------------------------------------------------
# ПРИВЕТСТВИЕ
# --------------------------------------------------

@dp.message(CommandStart())
async def command_start(message: Message):
    users[message.from_user.id] = {
        "completed": 0,
        "current": 0,
        "mode": "progress"
    }

    await message.answer(
        "<b>Обратная сторона</b>\n\n"
        "Это интерактивный проект о скрытых последствиях "
        "употребления наркотиков.\n\n"
        "За привлекательными обещаниями может скрываться "
        "совсем другая реальность.\n\n"
        "Готов узнать её?",
        reply_markup=start_keyboard()
    )


# --------------------------------------------------
# НАЧАЛО ПРОХОЖДЕНИЯ
# --------------------------------------------------

@dp.callback_query(F.data == "start")
async def start_situations(callback: CallbackQuery):
    user_id = callback.from_user.id

    users[user_id] = {
        "completed": 0,
        "current": 1,
        "mode": "progress"
    }

    await callback.answer()
    await show_situation(callback.message, 1)


# --------------------------------------------------
# РАСКРЫТИЕ ОБРАТНОЙ СТОРОНЫ
# --------------------------------------------------

@dp.callback_query(F.data.startswith("reveal:"))
async def reveal_situation(callback: CallbackQuery):
    user_id = callback.from_user.id
    number = int(callback.data.split(":")[1])

    if user_id not in users:
        await callback.answer(
            "Нажми «Начать», чтобы пройти проект заново.",
            show_alert=True
        )
        return

    situation = situations[number - 1]

    user = users[user_id]
    user["current"] = number

    if user["mode"] == "progress":
        user["completed"] = max(
            user["completed"],
            number
        )

    text = (
        f"<b>{situation['title']}</b>\n\n"
        f"<b>Обратная сторона</b>\n\n"
        f"{situation['reverse']}"
    )

    await callback.answer()

    keyboard = (
        next_keyboard(number)
        if user["mode"] == "progress"
        else InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="Вернуться к ситуациям",
                        callback_data="menu"
                    )
                ]
            ]
        )
    )

    await callback.message.edit_text(
        text,
        reply_markup=keyboard
    )


# --------------------------------------------------
# ПЕРЕХОД К СЛЕДУЮЩЕЙ СИТУАЦИИ
# --------------------------------------------------

@dp.callback_query(F.data.startswith("next:"))
async def next_situation(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in users:
        await callback.answer("Начни прохождение заново.")
        return

    previous_number = int(callback.data.split(":")[1])
    next_number = previous_number + 1

    users[user_id]["current"] = next_number

    await callback.answer()
    await show_situation(callback.message, next_number)


# --------------------------------------------------
# ИТОГ И ОТДЕЛЬНОЕ СООБЩЕНИЕ С КОНТАКТАМИ
# --------------------------------------------------

@dp.callback_query(F.data == "finish")
async def finish_situations(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in users or users[user_id]["completed"] < 4:
        await callback.answer(
            "Сначала пройди все четыре ситуации.",
            show_alert=True
        )
        return

    await callback.answer()

    # Отправляем общий итог отдельным сообщением
    await callback.message.answer(final_text)

    # После итога автоматически отправляем контакты
    contacts_text = (
        "<b>Если проблема коснулась тебя или твоего близкого</b>\n\n"
        "Не оставайся с проблемой один на один. Неважно, "
        "столкнулся ли ты с употреблением сам или переживаешь "
        "за другого человека, — помощь можно получить.\n\n"

        "<b>1. Экстренная помощь</b>\n"
        "<b>112</b> — единый номер экстренных служб.\n"
        "Если есть угроза жизни, человек потерял сознание, "
        "испытывает трудности с дыханием или есть подозрение "
        "на отравление — звони немедленно.\n\n"

        "<b>2. Психологическая поддержка</b>\n"
        "<b>8 800 2000-122</b> — бесплатный и анонимный "
        "круглосуточный телефон доверия для детей, подростков "
        "и родителей.\n"
        "<b>124</b> — короткий номер Детского телефона доверия "
        "с мобильного телефона.\n\n"

        "<b>+7 (495) 989-50-50</b> — телефон экстренной "
        "психологической помощи МЧС России. Работает круглосуточно.\n\n"

        "<b>3. Помощь при зависимости</b>\n"
        "Если ты или твой близкий столкнулись с наркотической "
        "зависимостью, можно обратиться в государственный "
        "наркологический диспансер по месту жительства. "
        "Специалисты помогут определить дальнейшие шаги "
        "и подобрать необходимую помощь.\n\n"

        "<b>Обратиться за помощью — не слабость. "
        "Не жди, пока ситуация станет критической.</b>"
    )

    await callback.message.answer(
        contacts_text,
        reply_markup=contacts_keyboard()
    )

    users[user_id]["mode"] = "finished"


# --------------------------------------------------
# МЕНЮ ПРОЙДЕННЫХ СИТУАЦИЙ
# --------------------------------------------------

@dp.callback_query(F.data == "menu")
async def open_menu(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in users:
        await callback.answer("Начни прохождение заново.")
        return

    if users[user_id]["completed"] < 4:
        await callback.answer(
            "Меню откроется после прохождения всех ситуаций.",
            show_alert=True
        )
        return

    users[user_id]["mode"] = "menu"

    await callback.answer()

    await callback.message.answer(
        "<b>Выбери ситуацию, к которой хочешь вернуться.</b>",
        reply_markup=menu_keyboard()
    )


@dp.callback_query(F.data.startswith("open:"))
async def open_selected_situation(callback: CallbackQuery):
    user_id = callback.from_user.id
    number = int(callback.data.split(":")[1])

    if user_id not in users:
        await callback.answer("Начни прохождение заново.")
        return

    if users[user_id]["completed"] < 4:
        await callback.answer(
            "Сначала пройди все четыре ситуации.",
            show_alert=True
        )
        return

    users[user_id]["mode"] = "menu"
    users[user_id]["current"] = number

    await callback.answer()

    situation = situations[number - 1]

    await callback.message.answer(
        f"<b>{situation['title']}</b>\n\n"
        f"{situation['intro']}",
        reply_markup=reveal_keyboard(number)
    )


# --------------------------------------------------
# ЗАПУСК БОТА
# --------------------------------------------------

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

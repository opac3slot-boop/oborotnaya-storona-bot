
import asyncio
import os
from pathlib import Path
from io import BytesIO

from PIL import Image, ImageOps

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    BufferedInputFile,
    InputMediaPhoto,
)
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode


# ==================================================
# НАСТРОЙКИ
# ==================================================

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

# Фотографии находятся в папке photos рядом с bot.py
PHOTO_DIR = Path(__file__).parent / "photos"

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()

# Состояния пользователей
users = {}


# ==================================================
# ИСТОРИИ
# ==================================================

stories = {
    "mac": {
        "name": "Мак Миллер",
        "years": "1992–2018",
        "color": "mac_miller_color.jpg",
        "bw": "mac_miller_bw.jpg",
        "bio": (
            "Американский рэпер и музыкальный продюсер. "
            "Получил известность благодаря альбому "
            "<i>Blue Slide Park</i>, который возглавил "
            "американский чарт Billboard 200. "
            "Выпустил несколько успешных альбомов "
            "и стал заметной фигурой хип-хоп-сцены."
        ),
        "death": (
            "Умер в возрасте 26 лет. Причиной смерти стала "
            "случайная передозировка: в организме обнаружили "
            "фентанил, кокаин и алкоголь."
        )
    },

    "philip": {
        "name": "Филип Сеймур Хоффман",
        "years": "1967–2014",
        "color": "philip_color.webp",
        "bw": "philip_bw.jpg",
        "bio": (
            "Американский актёр и режиссёр. "
            "Лауреат премии «Оскар» за роль в фильме "
            "<i>Капоте</i>. Снимался в фильмах "
            "<i>Голодные игры</i>, <i>Мастер</i> "
            "и многих других известных картинах."
        ),
        "death": (
            "Умер в возрасте 46 лет. Причиной смерти стала "
            "острая смешанная интоксикация наркотическими "
            "веществами, включая героин, кокаин, амфетамины "
            "и бензодиазепины."
        )
    },

    "gorhenev": {
        "name": "Михаил Горшенёв",
        "years": "1973–2013",
        "color": "gorhenev_color.png",
        "bw": "gorhenev_bw.webp",
        "bio": (
            "Российский музыкант, вокалист и лидер группы "
            "«Король и Шут». Один из самых узнаваемых "
            "исполнителей российской панк-рок-сцены. "
            "Группа получила широкую известность благодаря "
            "своему необычному стилю и музыкальным историям."
        ),
        "death": (
            "Умер в возрасте 39 лет. Согласно заключению "
            "следствия, причиной смерти стала токсическая "
            "кардиомиопатия с острой сердечной недостаточностью. "
            "Отмечалось употребление алкоголя и морфина."
        )
    },

    "angus": {
        "name": "Ангус Клауд",
        "years": "1998–2023",
        "color": "angus_cloud_color.jpg",
        "bw": "angus_cloud_bw.jpg",
        "bio": (
            "Американский актёр, получивший известность "
            "благодаря роли Фезко в сериале <i>Эйфория</i>. "
            "Его персонаж стал одним из самых запоминающихся "
            "героев проекта."
        ),
        "death": (
            "Умер в возрасте 25 лет. Причиной смерти стала "
            "случайная острая интоксикация в результате "
            "совместного воздействия фентанила, кокаина, "
            "метамфетамина и бензодиазепинов."
        )
    },

    "lilpeep": {
        "name": "Lil Peep",
        "years": "1996–2017",
        "color": "lil_peep_color.png",
        "bw": "lil_peep_bw.jpg",
        "bio": (
            "Американский рэпер и автор песен. "
            "Стал одним из представителей жанра emo rap. "
            "Его музыка объединила элементы хип-хопа, "
            "рока и эмо-культуры. После смерти его творчество "
            "получило ещё большую известность."
        ),
        "death": (
            "Умер в возрасте 21 года. Причиной смерти стала "
            "случайная передозировка фентанилом и алпразоламом."
        )
    }
}


# ==================================================
# ТЕКСТЫ СООБЩЕНИЙ
# ==================================================

WELCOME_TEXT = (
    "<b>ОБОРОТНАЯ СТОРОНА</b>\n\n"
    "Привет!\n\n"
    "Перед тобой истории известных людей, "
    "которые добились успеха в музыке и кино.\n\n"
    "Узнай их поближе и посмотри на их судьбы "
    "с другой стороны.\n\n"
    "<i>Помни об обратной стороне.</i>"
)

STORIES_TEXT = (
    "<b>Ты знаешь этих людей?</b>\n\n"
    "Выбери одного из них, чтобы узнать его историю."
)

FINAL_TEXT = (
    "<b>Оборотная сторона</b>\n\n"
    "У каждого из них был талант, признание и будущее. "
    "Они могли создавать, вдохновлять и жить дальше. "
    "Но наркотики оборвали их истории.\n\n"
    "Не позволяй им оборвать твою. "
    "<b>Помни об обратной стороне.</b>"
)

CONTACTS_TEXT = (
    "<b>Куда обратиться за помощью</b>\n\n"
    "<b>Горячие линии по вопросам зависимости</b>\n\n"
    "<b>8 800 600-77-72</b> — Национальный "
    "Антинаркотический Союз.\n\n"
    "<b>8 800 301-94-60</b> — реабилитационный "
    "центр «Новое Начало».\n\n"
    "<b>8 800 511-36-15</b> — центр «Источник Надежды», "
    "помощь зависимым и их близким.\n\n"
    "<b>Государственные службы</b>\n\n"
    "<b>8 495 637-70-70</b> — НМИЦ им. В. П. Сербского, "
    "психологическая и психиатрическая помощь.\n\n"
    "<b>112</b> — единый номер экстренных служб."
)


# ==================================================
# КЛАВИАТУРЫ
# ==================================================

def main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Куда обратиться, если есть проблема",
                    callback_data="contacts"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Посмотреть истории",
                    callback_data="stories"
                )
            ]
        ]
    )


def contacts_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Вернуться в главное меню",
                    callback_data="home"
                )
            ]
        ]
    )


def stories_keyboard():
    buttons = []

    for key, story in stories.items():
        buttons.append([
            InlineKeyboardButton(
                text=story["name"],
                callback_data=f"person:{key}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="Главное меню",
            callback_data="home"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def reveal_keyboard(key):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Посмотреть обратную сторону",
                    callback_data=f"reveal:{key}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="К другим историям",
                    callback_data="stories"
                )
            ]
        ]
    )


def after_reveal_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="К другим историям",
                    callback_data="stories"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Главное меню",
                    callback_data="home"
                )
            ]
        ]
    )


def final_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Куда обратиться, если есть проблема",
                    callback_data="contacts"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Вернуться к историям",
                    callback_data="stories"
                )
            ]
        ]
    )


# ==================================================
# ОБРАБОТКА ФОТОГРАФИЙ
# ==================================================

def prepare_photo(filename):
    """
    Автоматически обрезает фотографию до квадрата 1:1.
    Исходный файл не изменяется.
    """

    path = PHOTO_DIR / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Не найдена фотография: {path}"
        )

    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original)
        image = image.convert("RGB")

        image = ImageOps.fit(
            image,
            (1080, 1080),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.4)
        )

        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=92)
        buffer.seek(0)

        return BufferedInputFile(
            buffer.getvalue(),
            filename="photo.jpg"
        )


# ==================================================
# ПОКАЗ ГЛАВНОГО МЕНЮ
# ==================================================

async def show_home(message):
    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_keyboard()
    )


@dp.message(CommandStart())
async def command_start(message: Message):
    user_id = message.from_user.id

    users[user_id] = {
        "viewed": set(),
        "final_shown": False
    }

    await show_home(message)


@dp.callback_query(F.data == "home")
async def home_callback(callback: CallbackQuery):
    await callback.answer()
    await show_home(callback.message)


# ==================================================
# РАЗДЕЛ ПОМОЩИ
# ==================================================

@dp.callback_query(F.data == "contacts")
async def contacts_callback(callback: CallbackQuery):
    await callback.answer()

    await callback.message.answer(
        CONTACTS_TEXT,
        reply_markup=contacts_keyboard()
    )


# ==================================================
# СПИСОК ИСТОРИЙ
# ==================================================

@dp.callback_query(F.data == "stories")
async def stories_callback(callback: CallbackQuery):
    await callback.answer()

    await callback.message.answer(
        STORIES_TEXT,
        reply_markup=stories_keyboard()
    )


# ==================================================
# ОТКРЫТИЕ ИСТОРИИ
# ==================================================

@dp.callback_query(F.data.startswith("person:"))
async def person_callback(callback: CallbackQuery):
    key = callback.data.split(":", 1)[1]

    if key not in stories:
        await callback.answer("История не найдена.")
        return

    story = stories[key]

    try:
        photo = prepare_photo(story["color"])

        await callback.answer()

        await callback.message.answer_photo(
            photo=photo,
            caption=(
                f"<b>{story['name']} ({story['years']})</b>\n\n"
                f"{story['bio']}"
            ),
            reply_markup=reveal_keyboard(key)
        )

    except FileNotFoundError as error:
        await callback.answer(
            str(error),
            show_alert=True
        )


# ==================================================
# ПОКАЗ ОБРАТНОЙ СТОРОНЫ
# ==================================================

@dp.callback_query(F.data.startswith("reveal:"))
async def reveal_callback(callback: CallbackQuery):
    key = callback.data.split(":", 1)[1]

    if key not in stories:
        await callback.answer("История не найдена.")
        return

    story = stories[key]
    user_id = callback.from_user.id

    if user_id not in users:
        users[user_id] = {
            "viewed": set(),
            "final_shown": False
        }

    try:
        photo = prepare_photo(story["bw"])

        media = InputMediaPhoto(
            media=photo,
            caption=(
                f"<b>{story['name']} ({story['years']})</b>\n\n"
                f"{story['death']}"
            ),
            parse_mode=ParseMode.HTML
        )

        await callback.message.edit_media(
            media=media,
            reply_markup=after_reveal_keyboard()
        )

        await callback.answer()

        # Запоминаем просмотренную историю
        users[user_id]["viewed"].add(key)

        # После просмотра всех пяти историй
        if (
            len(users[user_id]["viewed"]) == len(stories)
            and not users[user_id]["final_shown"]
        ):
            users[user_id]["final_shown"] = True

            await callback.message.answer(
                FINAL_TEXT,
                reply_markup=final_keyboard()
            )

    except FileNotFoundError as error:
        await callback.answer(
            str(error),
            show_alert=True
        )


# ==================================================
# ЗАПУСК
# ==================================================

async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

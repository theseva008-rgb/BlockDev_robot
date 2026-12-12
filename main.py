import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# --- НАСТРОЙКИ ---
TOKEN = os.getenv("BOT_TOKEN")
SITE_URL = "https://blockdev.store"
SUPPORT_URL = "@BlockDev_support"  # Укажите ваш реальный юзернейм поддержки

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# Главная клавиатура с вашими кастомными иконками
def get_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Купить сборку",
            callback_data="buy_build",
            icon_custom_emoji_id="5927169041595634481"
        )],
        [InlineKeyboardButton(
            text="Профиль",
            callback_data="profile",
            icon_custom_emoji_id="5908808657700655253"
        )],
        [InlineKeyboardButton(
            text="Правила",
            callback_data="rules",
            icon_custom_emoji_id="5877597667231534929"
        )],
        [InlineKeyboardButton(
            text="Тех. поддержка",
            url=SUPPORT_URL,
            icon_custom_emoji_id="5877396173135811032"
        )],
        [InlineKeyboardButton(
            text="Баги и исправления",
            callback_data="bugs",
            icon_custom_emoji_id="5988023995125993550"
        )]
    ])

# Клавиатура для раздела "Купить сборку"
def get_buy_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Перейти на сайт",
            url=SITE_URL,
            icon_custom_emoji_id="5879585266426973039"
        )],
        [InlineKeyboardButton(
            text="← Главное меню",
            callback_data="back_to_main"
        )]
    ])

# Кнопка "Главное меню" для остальных разделов
def get_back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← Главное меню", callback_data="back_to_main")]
    ])

# Текст главного меню (BlockDev)
def get_main_text(first_name: str) -> str:
    return (
        f'<tg-emoji emoji-id="5994750571041525522">👋</tg-emoji> <b>Привет, {first_name}!</b>\n\n'
        f"Добро пожаловать в сервис выдачи сборок <b>BlockDev</b>.\n"
        f"Здесь вы можете приобрести сборку сервера, получить купленный архив и управлять привязкой IP-адресов.\n\n"
        f'<tg-emoji emoji-id="5931778537936657593">📲</tg-emoji> <b>Выберите действие:</b>'
    )

# Команда /start
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_name = message.from_user.first_name or "Пользователь"
    await message.answer(
        text=get_main_text(user_name),
        reply_markup=get_main_keyboard()
    )

# Возврат в главное меню
@dp.callback_query(F.data == "back_to_main")
async def cb_back_to_main(callback: types.CallbackQuery):
    user_name = callback.from_user.first_name or "Пользователь"
    await callback.message.edit_text(
        text=get_main_text(user_name),
        reply_markup=get_main_keyboard()
    )
    await callback.answer()

# Раздел: Купить сборку
@dp.callback_query(F.data == "buy_build")
async def cb_buy_build(callback: types.CallbackQuery):
    text = (
        f'<tg-emoji emoji-id="5879585266426973039">🌐</tg-emoji> <b>Оплата теперь на сайте</b>\n\n'
        f"В связи с правилами Telegram мы перенесли все оплаты на сайт <b>BlockDev</b>.\n\n"
        f'<tg-emoji emoji-id="5927169041595634481">💳</tg-emoji> Любая оплата доступна только на сайте.\n'
        f'<tg-emoji emoji-id="5931778537936657593">📲</tg-emoji> Перейдите на <a href="{SITE_URL}">blockdev.store</a> и войдите через этот Telegram-аккаунт.\n\n'
        f"<i>После оплаты покупка появится в вашем профиле.</i>"
    )
    await callback.message.edit_text(
        text=text,
        reply_markup=get_buy_keyboard()
    )
    await callback.answer()

# Раздел: Профиль
@dp.callback_query(F.data == "profile")
async def cb_profile(callback: types.CallbackQuery):
    user = callback.from_user
    text = (
        f"👤 <b>Ваш профиль</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"📦 Купленных сборок: <b>0</b>\n"
        f"🌐 Привязанный IP: <b>Не указан</b>"
    )
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard())
    await callback.answer()

# Раздел: Правила
@dp.callback_query(F.data == "rules")
async def cb_rules(callback: types.CallbackQuery):
    text = (
        "📋 <b>Правила сервиса BlockDev</b>\n\n"
        "1. Запрещена перепродажа и слив купленных сборок.\n"
        "2. Привязка осуществляется строго на 1 IP-адрес сервера.\n"
        "3. Возврат средств после выдачи архива не производится."
    )
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard())
    await callback.answer()

# Раздел: Баги и исправления
@dp.callback_query(F.data == "bugs")
async def cb_bugs(callback: types.CallbackQuery):
    text = (
        "🔧 <b>Баги и исправления</b>\n\n"
        "Актуальная версия сборки: <b>v1.0</b>\n"
        "• Исправлены мелкие недочеты в конфигурации.\n"
        "• Оптимизирована работа плагинов."
    )
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard())
    await callback.answer()

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

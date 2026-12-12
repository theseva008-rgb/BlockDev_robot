import os
import json
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# --- НАСТРОЙКИ ---
TOKEN = os.getenv("BOT_TOKEN")
SITE_URL = "https://blockdev.store"
SUPPORT_URL = "https://t.me/BlockDev_support"
ADMIN_ID = 123456789  # Впишите сюда ваш числовой Telegram ID (узнать в @userinfobot)
DB_FILE = "reports.json"

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# --- СОХРАНЕНИЕ И ЗАГРУЗКА ОБРАЩЕНИЙ ---
def load_data():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"reports": {}, "next_id": 1}

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

db = load_data()

class BugReportState(StatesGroup):
    waiting_for_report = State()

# --- КЛАВИАТУРЫ ---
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

def get_bugs_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Сообщить о баге",
            callback_data="report_bug",
            icon_custom_emoji_id="5877530150345641603"
        )],
        [InlineKeyboardButton(
            text="Мои обращения",
            callback_data="my_reports",
            icon_custom_emoji_id="5877597667231534929"
        )],
        [InlineKeyboardButton(
            text="← Главное меню",
            callback_data="back_to_main"
        )]
    ])

def get_back_keyboard(callback_data: str = "back_to_main") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← Назад", callback_data=callback_data)]
    ])

def get_main_text(first_name: str) -> str:
    return (
        f'<tg-emoji emoji-id="5994750571041525522">👋</tg-emoji> <b>Привет, {first_name}!</b>\n\n'
        f"Добро пожаловать в сервис выдачи сборок <b>BlockDev</b>.\n"
        f"Здесь вы можете приобрести сборку сервера, получить купленный архив и управлять привязкой IP-адресов.\n\n"
        f'<tg-emoji emoji-id="5931778537936657593">📲</tg-emoji> <b>Выберите действие:</b>'
    )

# --- ОБРАБОТЧИКИ ---
@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    user_name = message.from_user.first_name or "Пользователь"
    await message.answer(
        text=get_main_text(user_name),
        reply_markup=get_main_keyboard()
    )

@dp.callback_query(F.data == "back_to_main")
async def cb_back_to_main(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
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
    await callback.message.edit_text(text=text, reply_markup=get_buy_keyboard())
    await callback.answer()

# Раздел: Баги и исправления
@dp.callback_query(F.data == "bugs")
async def cb_bugs(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    text = (
        f'<tg-emoji emoji-id="5988023995125993550">🔧</tg-emoji> <b>Баги и исправления · BlockDev</b>\n\n'
        f"Нашли ошибку? Опишите её здесь и приложите скриншот, видео или лог. "
        f"Обращение получит номер, а его статус можно будет проверить в любое время.\n\n"
        f"<blockquote>Укажите, как повторить ошибку, что ожидали и что произошло. Пожалуйста, не присылайте пароли и токены.</blockquote>"
    )
    await callback.message.edit_text(text=text, reply_markup=get_bugs_keyboard())
    await callback.answer()

# Нажатие "Сообщить о баге"
@dp.callback_query(F.data == "report_bug")
async def cb_report_bug(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(BugReportState.waiting_for_report)
    text = (
        f'<tg-emoji emoji-id="5877530150345641603">➕</tg-emoji> <b>Новое обращение · BlockDev</b>\n\n'
        f"Опишите проблему одним сообщением (можно прикрепить скриншот, видео или файл лога):"
    )
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("bugs"))
    await callback.answer()

# Прием текста/медиа баг-репорта от пользователя
@dp.message(BugReportState.waiting_for_report)
async def process_bug_report(message: types.Message, state: FSMContext):
    user_id = str(message.from_user.id)
    ticket_id = db["next_id"]
    db["next_id"] += 1

    description = message.text or message.caption or "[Медиафайл / Лог без текста]"
    db["reports"].setdefault(user_id, []).append({
        "id": ticket_id,
        "text": description[:120],
        "status": "На рассмотрении"
    })
    save_data(db)

    await state.clear()

    # Уведомление админу
    if ADMIN_ID != 123456789:
        try:
            username = f"@{message.from_user.username}" if message.from_user.username else f"ID {user_id}"
            await bot.send_message(
                ADMIN_ID,
                f"<b>Новый баг-репорт #{ticket_id}</b>\n"
                f"От: {username} (<code>{user_id}</code>)\n\n"
                f"<blockquote>{description}</blockquote>"
            )
            if not message.text:
                await message.copy_to(ADMIN_ID)
        except Exception as e:
            logging.error(f"Не удалось отправить баг админу: {e}")

    await message.answer(
        f'<tg-emoji emoji-id="5825794181183836432">✅</tg-emoji> <b>Обращение #{ticket_id} успешно создано!</b>\n\n'
        f"Статус: <b>На рассмотрении</b>\n"
        f"Вы можете отслеживать его в разделе «Мои обращения».",
        reply_markup=get_back_keyboard("bugs")
    )

# Раздел: Мои обращения
@dp.callback_query(F.data == "my_reports")
async def cb_my_reports(callback: types.CallbackQuery):
    user_id = str(callback.from_user.id)
    user_tickets = db["reports"].get(user_id, [])

    if not user_tickets:
        text = (
            f'<tg-emoji emoji-id="5877597667231534929">📋</tg-emoji> <b>Мои обращения</b>\n\n'
            f"У вас пока нет активных обращений."
        )
    else:
        lines = [f'<tg-emoji emoji-id="5877597667231534929">📋</tg-emoji> <b>Мои обращения:</b>\n']
        for t in user_tickets:
            lines.append(f"• <b>#{t['id']}</b> — {t['status']}\n  <i>{t['text']}</i>")
        text = "\n".join(lines)

    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("bugs"))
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
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("back_to_main"))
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
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("back_to_main"))
    await callback.answer()

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

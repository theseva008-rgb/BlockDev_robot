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
DOCS_URL = "https://blockdev.store"
SUPPORT_URL = "https://t.me/BlockDev_support"

# ВАЖНО: Замените 123456789 на ваш реальный ID (узнать в @userinfobot)
ADMIN_ID = 7259365047  
DB_FILE = "reports.json"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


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


RULES_PAGES = {
    1: (
        '<tg-emoji emoji-id="5956561916573782596">📄</tg-emoji> <b>Правила и документы · 1/5</b>\n\n'
        '<b>1. Согласие и принятие условий</b>\n'
        'Перед началом использования бота, сайта и любых цифровых сервисов <b>BlockDev</b> пользователь обязан в полном объёме ознакомиться с настоящими Правилами, Пользовательским соглашением и Политикой конфиденциальности.\n\n'
        'Нажимая кнопку «Принять правила и документы» или продолжая взаимодействие с сервисом, вы подтверждаете своё полное и безоговорочное согласие со всеми действующими документами в актуальной редакции.\n\n'
        '<b>2. Изменение правил и регламентов</b>\n'
        'Администрация сервиса оставляет за собой право в одностороннем порядке дополнять или изменять настоящие Правила и юридические документы.\n'
        '• Актуальные редакции всегда открыто доступны в разделе «Правила и документы» в боте и на официальном сайте.\n'
        '• При внесении существенных изменений сервис может запросить повторное подтверждение согласия перед продолжением работы.'
    ),
    2: (
        '<tg-emoji emoji-id="5927169041595634481">💳</tg-emoji> <b>Правила сервиса · 2/5</b>\n\n'
        '<b>3. Приобретение товаров и возврат средств</b>\n'
        '• Актуальная стоимость каждого цифрового товара и доступные способы оплаты (CryptoBot USDT, Telegram Stars, СБП) детально указываются в карточке соответствующей сборки до совершения платежа.\n'
        '• После предоставления доступа к цифровому продукту (выдачи персональных архивов, лицензионных файлов или активации привязки IP) возврат средств не производится, за исключением случаев, прямо предусмотренных Пользовательским соглашением.\n\n'
        '<tg-emoji emoji-id="6005682147573109056">🔄</tg-emoji> <b>4. Пожизненные обновления сборок</b>\n'
        'Каждый добросовестный покупатель, соблюдающий установленные правила сервиса, бесплатно получает все обновления приобретённого товара на протяжении всего срока активной разработки и поддержки сборки командой <b>BlockDev</b>.'
    ),
    3: (
        '<tg-emoji emoji-id="6019523512908124649">🔒</tg-emoji> <b>Правила сервиса · 3/5</b>\n\n'
        '<b>5. Защита продуктов и лицензирование</b>\n'
        'Все сборки, конфигурации и программные плагины <b>BlockDev</b> оснащены специализированными средствами валидации лицензий:\n'
        '• Строго запрещено взламывать, крякать, декомпилировать, модифицировать встроенные средства защиты или пытаться обойти серверную систему лицензирования.\n'
        '• Любые попытки вмешательства в алгоритмы защиты влекут немедленную и безвозвратную блокировку лицензии.\n\n'
        '<tg-emoji emoji-id="5920344347152224466">👤</tg-emoji> <b>6. Передача доступа и третьи лица</b>\n'
        '• Лицензия выдаётся персонально покупателю. Перепродажа, дарение или передача цифровых товаров третьим лицам категорически запрещены.\n'
        '• <i>Исключение:</i> разрешена установка сборки на сервер под управлением вашего штатного технического администратора. При этом всю фактическую ответственность за сохранность файлов несёт непосредственно владелец лицензии.'
    ),
    4: (
        '<tg-emoji emoji-id="5879585266426973039">🌐</tg-emoji> <b>Правила сервиса · 4/5</b>\n\n'
        '<b>7. Запрет на публикацию и сливы</b>\n'
        'Строжайше запрещено любое несанкционированное распространение материалов проекта:\n'
        '• Запрещено выкладывать сборки, плагины, архивы, лицензионные ключи, инструкции, ссылки и сопутствующие файлы в открытый доступ.\n'
        '• Запрещена передача материалов в каналы со сливами, закрытые складчины или форумы.\n'
        '• Нарушение данного пункта влечёт перманентный бан во всех сервисах и блокировку всех привязок IP.\n\n'
        '<tg-emoji emoji-id="5988023995125993550">🛠</tg-emoji> <b>8. Безопасность инфраструктуры</b>\n'
        'Запрещены любые действия, направленные на дестабилизацию или нарушение работы бота, серверов лицензирования, платёжных шлюзов, маршрутизации и API сервиса.'
    ),
    5: (
        '<tg-emoji emoji-id="5931409969613116639">🛡</tg-emoji> <b>Правила сервиса · 5/5</b>\n\n'
        '<b>9. Реферальная система</b>\n'
        'Реферальная программа создана для поощрения реальных приглашённых участников:\n'
        '• Запрещено злоупотреблять программой: регистрировать собственные твинки, использовать накрутки, фиктивные аккаунты или любые схемы искусственного фарма бонусов.\n'
        '• При выявлении нарушений администрация аннулирует начисления и ограничивает доступ к программе.\n\n'
        '<tg-emoji emoji-id="5877396173135811032">💬</tg-emoji> <b>10. Официальная поддержка</b>\n'
        'Для связи с администрацией используется исключительно официальный Telegram-аккаунт @BlockDev_support. Все вопросы оплаты, выдачи товаров, консультаций и настройки решаются только через кнопку «Поддержка».\n\n'
        '<b>11. Ответственность и санкции</b>\n'
        'Правила действуют по прецедентной системе: администрация вправе признать действие нарушением и применить санкции при угрозе безопасности проекта. Уважайте труд разработчиков!'
    )
}


def get_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Купить сборку", callback_data="buy_build", icon_custom_emoji_id="5927169041595634481")],
        [InlineKeyboardButton(text="Профиль", callback_data="profile", icon_custom_emoji_id="5908808657700655253")],
        [InlineKeyboardButton(text="Правила", callback_data="rules_page:1", icon_custom_emoji_id="5877597667231534929")],
        [InlineKeyboardButton(text="Тех. поддержка", url=SUPPORT_URL, icon_custom_emoji_id="5877396173135811032")],
        [InlineKeyboardButton(text="Баги и исправления", callback_data="bugs", icon_custom_emoji_id="5988023995125993550")]
    ])


def get_rules_keyboard(page: int) -> InlineKeyboardMarkup:
    total_pages = len(RULES_PAGES)
    nav_row = []
    
    if page > 1:
        nav_row.append(InlineKeyboardButton(text="← Назад", callback_data=f"rules_page:{page - 1}"))
        
    nav_row.append(InlineKeyboardButton(text=f"{page} / {total_pages}", callback_data="noop"))
    
    if page < total_pages:
        nav_row.append(InlineKeyboardButton(text="Вперед", callback_data=f"rules_page:{page + 1}", icon_custom_emoji_id="5931778537936657593"))

    return InlineKeyboardMarkup(inline_keyboard=[
        nav_row,
        [InlineKeyboardButton(text="Документы и соглашения", url=DOCS_URL, icon_custom_emoji_id="5877597667231534929")],
        [InlineKeyboardButton(text="← Главное меню", callback_data="back_to_main")]
    ])


def get_buy_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Перейти на сайт", url=SITE_URL, icon_custom_emoji_id="5879585266426973039")],
        [InlineKeyboardButton(text="← Главное меню", callback_data="back_to_main")]
    ])


def get_bugs_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Сообщить о баге", callback_data="report_bug", icon_custom_emoji_id="5877530150345641603")],
        [InlineKeyboardButton(text="Мои обращения", callback_data="my_reports", icon_custom_emoji_id="5877597667231534929")],
        [InlineKeyboardButton(text="← Главное меню", callback_data="back_to_main")]
    ])


def get_back_keyboard(callback_data: str = "back_to_main") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← Назад", callback_data=callback_data)]
    ])


def get_admin_report_keyboard(ticket_id: int, user_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Отметить как просмотренное", callback_data=f"mark_viewed:{ticket_id}:{user_id}", icon_custom_emoji_id="5879585266426973039")]
    ])


def get_main_text(first_name: str) -> str:
    return (
        f'<tg-emoji emoji-id="5994750571041525522">👋</tg-emoji> <b>Привет, {first_name}!</b>\n\n'
        f'Добро пожаловать в сервис выдачи сборок <b>BlockDev</b>.\n'
        f'Здесь вы можете приобрести сборку сервера, получить купленный архив и управлять привязкой IP-адресов.\n\n'
        f'<tg-emoji emoji-id="5931778537936657593">📲</tg-emoji> <b>Выберите действие:</b>'
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    user_name = message.from_user.first_name or "Пользователь"
    await message.answer(text=get_main_text(user_name), reply_markup=get_main_keyboard())


@dp.callback_query(F.data == "back_to_main")
async def cb_back_to_main(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    user_name = callback.from_user.first_name or "Пользователь"
    await callback.message.edit_text(text=get_main_text(user_name), reply_markup=get_main_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "noop")
async def cb_noop(callback: types.CallbackQuery):
    await callback.answer()


@dp.callback_query(F.data.startswith("rules_page:"))
async def cb_rules_page(callback: types.CallbackQuery):
    page = int(callback.data.split(":")[1])
    text = RULES_PAGES.get(page, RULES_PAGES[1])
    await callback.message.edit_text(text=text, reply_markup=get_rules_keyboard(page))
    await callback.answer()


@dp.callback_query(F.data == "buy_build")
async def cb_buy_build(callback: types.CallbackQuery):
    text = (
        '<tg-emoji emoji-id="5879585266426973039">🌐</tg-emoji> <b>Оплата теперь на сайте</b>\n\n'
        'В связи с правилами Telegram мы перенесли все оплаты на сайт BlockDev.\n\n'
        '<tg-emoji emoji-id="5927169041595634481">💳</tg-emoji> Любая оплата доступна только на сайте.\n'
        '<tg-emoji emoji-id="5931778537936657593">📲</tg-emoji> Перейдите на blockdev.store и войдите через этот Telegram-аккаунт.\n\n'
        'После оплаты покупка появится в вашем профиле.'
    )
    await callback.message.edit_text(text=text, reply_markup=get_buy_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "bugs")
async def cb_bugs(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    text = (
        '<tg-emoji emoji-id="5956561916573782596">🔧</tg-emoji> <b>Баги и исправления · BlockDev</b>\n\n'
        'Нашли ошибку? Опишите её здесь и приложите скриншот, видео или лог. '
        'Обращение получит номер, а его статус можно будет проверить в любое время.\n\n'
        '<blockquote>Укажите, как повторить ошибку, что ожидали и что произошло. Пожалуйста, не присылайте пароли и токены.</blockquote>'
    )
    await callback.message.edit_text(text=text, reply_markup=get_bugs_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "report_bug")
async def cb_report_bug(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(BugReportState.waiting_for_report)
    text = (
        '<tg-emoji emoji-id="5877530150345641603">➕</tg-emoji> <b>Новое обращение · BlockDev</b>\n\n'
        'Опишите проблему одним сообщением (можно прикрепить скриншот, видео или файл лога):'
    )
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("bugs"))
    await callback.answer()


@dp.message(BugReportState.waiting_for_report)
async def process_bug_report(message: types.Message, state: FSMContext):
    user_id = str(message.from_user.id)
    ticket_id = db["next_id"]
    db["next_id"] += 1
    
    description = message.text or message.caption or "[Медиафайл / Лог без текста]"
    db["reports"].setdefault(user_id, []).append({
        "id": ticket_id,
        "text": description, 
        "status": "На рассмотрении"
    })
    save_data(db)
    await state.clear()

    if ADMIN_ID != 123456789:
        try:
            # Если есть юзернейм — показываем его, если нет — делаем кликабельную ссылку на имя
            if message.from_user.username:
                username = f"@{message.from_user.username}"
            else:
                username = f'<a href="tg://user?id={user_id}">{message.from_user.first_name}</a>'
            
            admin_text = (
                f'<tg-emoji emoji-id="5956561916573782596">🔧</tg-emoji> <b>Новое обращение #{ticket_id}</b>\n\n'
                f'<tg-emoji emoji-id="5877396173135811032">💬</tg-emoji> <b>От пользователя:</b> {username}\n'
                f'<tg-emoji emoji-id="5920344347152224466">👤</tg-emoji> <b>ID:</b> <code>{user_id}</code>\n\n'
                f'<tg-emoji emoji-id="5877597667231534929">📋</tg-emoji> <b>Текст обращения:</b>\n'
                f'<blockquote>{description}</blockquote>'
            )
            
            await bot.send_message(
                ADMIN_ID,
                admin_text,
                reply_markup=get_admin_report_keyboard(ticket_id, user_id)
            )
            if not message.text:
                await message.copy_to(chat_id=ADMIN_ID)
            
        except Exception as e:
            logging.error(f"Ошибка отправки админу: {e}")

    await message.answer(
        f'<tg-emoji emoji-id="5879585266426973039">✅</tg-emoji> <b>Обращение #{ticket_id} успешно создано!</b>\n\n'
        f'Статус: На рассмотрении\n'
        f'Вы можете отслеживать его в разделе «Мои обращения».',
        reply_markup=get_back_keyboard("bugs")
    )


@dp.callback_query(F.data == "my_reports")
async def cb_my_reports(callback: types.CallbackQuery):
    user_id = str(callback.from_user.id)
    user_tickets = db["reports"].get(user_id, [])
    if not user_tickets:
        text = (
            '<tg-emoji emoji-id="5877597667231534929">📋</tg-emoji> <b>Мои обращения</b>\n\n'
            'У вас пока нет активных обращений.'
        )
    else:
        lines = ['<tg-emoji emoji-id="5877597667231534929">📋</tg-emoji> <b>Мои обращения:</b>\n']
        for t in user_tickets:
            lines.append(f"• #{t['id']} — {t['status']}\n  {t['text']}")
        text = "\n".join(lines)
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("bugs"))
    await callback.answer()


@dp.callback_query(F.data == "profile")
async def cb_profile(callback: types.CallbackQuery):
    user = callback.from_user
    text = (
        f"👤 <b>Ваш профиль</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"📦 Купленных сборок: 0\n"
        f"🌐 Привязанный IP: Не указан"
    )
    await callback.message.edit_text(text=text, reply_markup=get_back_keyboard("back_to_main"))
    await callback.answer()


@dp.callback_query(F.data.startswith("mark_viewed:"))
async def cb_mark_viewed(callback: types.CallbackQuery):
    _, ticket_id_str, user_id = callback.data.split(":")
    ticket_id = int(ticket_id_str)

    user_tickets = db["reports"].get(user_id, [])
    found = False
    for t in user_tickets:
        if t["id"] == ticket_id:
            t["status"] = "Просмотрено"
            found = True
            break
            
    if found:
        save_data(db)
        await callback.message.edit_text(
            text=callback.message.html_text + '\n\n<tg-emoji emoji-id="5879585266426973039">✅</tg-emoji> <b>Статус обновлен: Просмотрено</b>',
            reply_markup=None
        )
        await callback.answer("Статус обращения изменен на «Просмотрено»!", show_alert=True)
    else:
        await callback.answer("Обращение не найдено в базе.", show_alert=True)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

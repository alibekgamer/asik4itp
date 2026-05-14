import re
from datetime import datetime

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from database import add_reminder, get_user_reminders, delete_reminder
from keyboards import main_menu, reminders_keyboard, cancel_keyboard

router = Router()

# ──────────────────────────────────────────────
# States
# ──────────────────────────────────────────────

class AddReminder(StatesGroup):
    waiting_text = State()
    waiting_datetime = State()


# ──────────────────────────────────────────────
# /start
# ──────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"👋 Привет, <b>{message.from_user.first_name}</b>!\n\n"
        "Я — твой личный помощник для напоминаний 🔔\n\n"
        "Я помогу тебе не забыть о важных делах — просто скажи мне "
        "<b>что</b> и <b>когда</b>, и я пришлю уведомление вовремя.\n\n"
        "📌 <b>Что я умею:</b>\n"
        "• Создавать напоминания на любую дату и время\n"
        "• Хранить все твои напоминания\n"
        "• Автоматически уведомлять в нужный момент\n"
        "• Удалять ненужные напоминания\n\n"
        "Используй меню ниже или команды:\n"
        "/add — добавить напоминание\n"
        "/list — мои напоминания\n"
        "/help — список всех команд",
        parse_mode="HTML",
        reply_markup=main_menu()
    )


# ──────────────────────────────────────────────
# Help
# ──────────────────────────────────────────────

@router.message(F.text == "❓ Помощь")
@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "📖 <b>Список доступных команд:</b>\n\n"
        "/start — запустить бота и увидеть приветствие\n"
        "/help — показать этот список команд\n"
        "/add — добавить новое напоминание\n"
        "/list — посмотреть все активные напоминания\n"
        "/cancel — отменить текущее действие\n\n"
        "─────────────────────\n"
        "📅 <b>Формат даты и времени:</b>\n"
        "<code>ДД.ММ.ГГГГ ЧЧ:ММ</code>\n"
        "Пример: <code>25.12.2025 09:00</code>\n\n"
        "─────────────────────\n"
        "💡 <b>Как добавить напоминание:</b>\n"
        "1️⃣ Нажми ➕ или введи /add\n"
        "2️⃣ Введи текст напоминания\n"
        "3️⃣ Введи дату и время\n"
        "4️⃣ Получи уведомление вовремя 🔔",
        parse_mode="HTML",
        reply_markup=main_menu()
    )


# ──────────────────────────────────────────────
# Add reminder — step 1: text
# ──────────────────────────────────────────────

@router.message(F.text == "➕ Добавить напоминание")
@router.message(Command("add"))
async def add_start(message: Message, state: FSMContext):
    await state.set_state(AddReminder.waiting_text)
    await message.answer(
        "📝 <b>Шаг 1/2</b>\n\nВведи текст напоминания:",
        parse_mode="HTML",
        reply_markup=cancel_keyboard()
    )


@router.message(AddReminder.waiting_text)
async def process_text(message: Message, state: FSMContext):
    if message.text == "🚫 Отмена":
        await state.clear()
        await message.answer("❌ Отменено.", reply_markup=main_menu())
        return

    await state.update_data(text=message.text)
    await state.set_state(AddReminder.waiting_datetime)
    await message.answer(
        "📅 <b>Шаг 2/2</b>\n\n"
        "Когда напомнить? Введи дату и время:\n\n"
        "<code>ДД.ММ.ГГГГ ЧЧ:ММ</code>\n"
        "Пример: <code>25.12.2025 09:00</code>",
        parse_mode="HTML",
        reply_markup=cancel_keyboard()
    )


# ──────────────────────────────────────────────
# Add reminder — step 2: datetime
# ──────────────────────────────────────────────

@router.message(AddReminder.waiting_datetime)
async def process_datetime(message: Message, state: FSMContext):
    if message.text == "🚫 Отмена":
        await state.clear()
        await message.answer("❌ Отменено.", reply_markup=main_menu())
        return

    raw = message.text.strip()
    # Accept formats: DD.MM.YYYY HH:MM or DD/MM/YYYY HH:MM
    raw = raw.replace("/", ".")
    pattern = r"^(\d{2})\.(\d{2})\.(\d{4})\s+(\d{2}):(\d{2})$"
    match = re.match(pattern, raw)

    if not match:
        await message.answer(
            "⚠️ Неверный формат! Попробуй ещё раз:\n\n"
            "<code>ДД.ММ.ГГГГ ЧЧ:ММ</code>\n"
            "Пример: <code>25.12.2025 09:00</code>",
            parse_mode="HTML"
        )
        return

    day, month, year, hour, minute = match.groups()
    try:
        remind_dt = datetime(int(year), int(month), int(day), int(hour), int(minute))
    except ValueError:
        await message.answer("⚠️ Некорректная дата. Попробуй ещё раз.")
        return

    if remind_dt <= datetime.now():
        await message.answer(
            "⚠️ Время напоминания уже прошло! Укажи будущую дату и время."
        )
        return

    data = await state.get_data()
    reminder_text = data["text"]
    remind_at_str = remind_dt.strftime("%Y-%m-%d %H:%M:%S")

    reminder_id = await add_reminder(
        user_id=message.from_user.id,
        text=reminder_text,
        remind_at=remind_at_str
    )

    await state.clear()
    await message.answer(
        f"✅ <b>Напоминание добавлено!</b>\n\n"
        f"📝 {reminder_text}\n"
        f"📅 {remind_dt.strftime('%d.%m.%Y в %H:%M')}\n"
        f"🆔 #{reminder_id}",
        parse_mode="HTML",
        reply_markup=main_menu()
    )


# ──────────────────────────────────────────────
# List reminders
# ──────────────────────────────────────────────

@router.message(F.text == "📋 Мои напоминания")
@router.message(Command("list"))
async def list_reminders(message: Message, state: FSMContext):
    await state.clear()
    reminders = await get_user_reminders(message.from_user.id)

    if not reminders:
        await message.answer(
            "📭 У тебя нет активных напоминаний.\n\n"
            "Нажми <b>➕ Добавить напоминание</b>, чтобы создать первое!",
            parse_mode="HTML",
            reply_markup=main_menu()
        )
        return

    text_lines = [f"📋 <b>Твои напоминания ({len(reminders)}):</b>\n"]
    for r in reminders:
        dt = datetime.strptime(r["remind_at"], "%Y-%m-%d %H:%M:%S")
        text_lines.append(
            f"🔔 <b>#{r['id']}</b> — {dt.strftime('%d.%m.%Y %H:%M')}\n"
            f"   📝 {r['text']}"
        )

    await message.answer(
        "\n\n".join(text_lines) + "\n\n👇 Нажми на напоминание, чтобы удалить:",
        parse_mode="HTML",
        reply_markup=reminders_keyboard(reminders)
    )


# ──────────────────────────────────────────────
# Delete reminder callback
# ──────────────────────────────────────────────

@router.callback_query(F.data.startswith("delete_"))
async def delete_reminder_cb(callback: CallbackQuery):
    reminder_id = int(callback.data.split("_")[1])
    deleted = await delete_reminder(reminder_id, callback.from_user.id)

    if deleted:
        await callback.answer("✅ Напоминание удалено!", show_alert=False)
        # Refresh list
        reminders = await get_user_reminders(callback.from_user.id)
        if not reminders:
            await callback.message.edit_text(
                "📭 Все напоминания удалены.",
                reply_markup=None
            )
        else:
            text_lines = [f"📋 <b>Твои напоминания ({len(reminders)}):</b>\n"]
            for r in reminders:
                dt = datetime.strptime(r["remind_at"], "%Y-%m-%d %H:%M:%S")
                text_lines.append(
                    f"🔔 <b>#{r['id']}</b> — {dt.strftime('%d.%m.%Y %H:%M')}\n"
                    f"   📝 {r['text']}"
                )
            await callback.message.edit_text(
                "\n\n".join(text_lines) + "\n\n👇 Нажми на напоминание, чтобы удалить:",
                parse_mode="HTML",
                reply_markup=reminders_keyboard(reminders)
            )
    else:
        await callback.answer("⚠️ Напоминание не найдено.", show_alert=True)


@router.callback_query(F.data == "close")
async def close_list(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer()


# ──────────────────────────────────────────────
# /cancel command
# ──────────────────────────────────────────────

@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    current = await state.get_state()
    if current is None:
        await message.answer("ℹ️ Нет активного действия для отмены.", reply_markup=main_menu())
        return
    await state.clear()
    await message.answer("❌ Действие отменено.", reply_markup=main_menu())


# ──────────────────────────────────────────────
# Fallback
# ──────────────────────────────────────────────

@router.message()
async def fallback(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🤔 Не понимаю эту команду. Используй меню ниже 👇",
        reply_markup=main_menu()
    )

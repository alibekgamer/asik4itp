from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить напоминание")],
            [KeyboardButton(text="📋 Мои напоминания")],
            [KeyboardButton(text="❓ Помощь")],
        ],
        resize_keyboard=True
    )


def reminders_keyboard(reminders: list[dict]) -> InlineKeyboardMarkup:
    buttons = []
    for r in reminders:
        short_text = r["text"][:25] + "..." if len(r["text"]) > 25 else r["text"]
        buttons.append([
            InlineKeyboardButton(
                text=f"🗑 {short_text} ({r['remind_at'][:16]})",
                callback_data=f"delete_{r['id']}"
            )
        ])
    buttons.append([InlineKeyboardButton(text="❌ Закрыть", callback_data="close")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🚫 Отмена")]],
        resize_keyboard=True
    )

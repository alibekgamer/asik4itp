import asyncio
import logging
from aiogram import Bot
from database import get_pending_reminders, mark_sent

logger = logging.getLogger(__name__)


async def check_reminders(bot: Bot):
    while True:
        try:
            reminders = await get_pending_reminders()
            for reminder in reminders:
                try:
                    await bot.send_message(
                        chat_id=reminder["user_id"],
                        text=(
                            f"🔔 <b>Напоминание!</b>\n\n"
                            f"📝 {reminder['text']}\n\n"
                            f"⏰ Время пришло!"
                        ),
                        parse_mode="HTML"
                    )
                    await mark_sent(reminder["id"])
                    logger.info(f"Sent reminder {reminder['id']} to user {reminder['user_id']}")
                except Exception as e:
                    logger.error(f"Failed to send reminder {reminder['id']}: {e}")
        except Exception as e:
            logger.error(f"Scheduler error: {e}")
        await asyncio.sleep(30)  # Проверяем каждые 30 секунд


async def start_scheduler(bot: Bot):
    asyncio.create_task(check_reminders(bot))
    logger.info("✅ Планировщик напоминаний запущен")

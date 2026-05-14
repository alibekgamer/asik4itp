import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from config import BOT_TOKEN
from database import init_db
from handlers import router
from scheduler import start_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def set_commands(bot: Bot):
    """Register bot commands visible in Telegram menu."""
    commands = [
        BotCommand(command="start",  description="🚀 Запустить бота"),
        BotCommand(command="help",   description="❓ Список команд"),
        BotCommand(command="add",    description="➕ Добавить напоминание"),
        BotCommand(command="list",   description="📋 Мои напоминания"),
        BotCommand(command="cancel", description="🚫 Отменить действие"),
    ]
    await bot.set_my_commands(commands)
    logger.info("✅ Команды бота зарегистрированы")


async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    await init_db()
    await set_commands(bot)
    await start_scheduler(bot)

    logger.info("🤖 Бот запущен!")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())

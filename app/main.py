import asyncio
import logging
from aiogram import Bot, Dispatcher
from app.config import Config
from app.bot.handlers import router

# Настройка логирования
logging.basicConfig(level=logging.INFO)

async def main():
    # Инициализируем бот и диспетчер
    bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()

    # Подключаем наш роутер с обработчиками
    dp.include_router(router)

    # Запускаем поллинг (опрос серверов Telegram на новые сообщения)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
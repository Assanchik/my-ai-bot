from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from app.services.ai import AIService
from app.services.context import ContextManager
from app.config import Config

# Создаем роутер
router = Router()

# Инициализируем сервисы
ai_service = AIService(Config.DEEPSEEK_API_KEY)
context_manager = ContextManager(Config.REDIS_URL)

@router.message(Command("start"))
async def cmd_start(message: Message):
    welcome_text = (
        "Привет! Я Мария. 😊\n\n"
        "Я здесь, чтобы ты мог просто поговорить. Расскажи, как прошел твой день?"
    )
    await message.answer(welcome_text)
    # Очищаем контекст при старте для нового чистого диалога
    context_manager.clear_context(message.from_user.id)

@router.message(Command("clear"))
async def cmd_clear(message: Message):
    context_manager.clear_context(message.from_user.id)
    await message.answer("Начинаем разговор с чистого листа! О чем хочешь поговорить?")

@router.message(F.text)  # Реагируем на любое текстовое сообщение
async def handle_text_message(message: Message):
    user_id = message.from_user.id
    user_message = message.text

    # 1. Получаем историю диалога для этого пользователя
    conversation_history = context_manager.get_context(user_id)

    # 2. Добавляем сообщение пользователя в историю и сразу сохраняем
    user_msg_dict = {"role": "user", "content": user_message}
    context_manager.save_context(user_id, user_msg_dict)

    # 3. Отправляем статус "печатает..."
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

    # 4. Получаем ответ от AI
    bot_reply = await ai_service.generate_response(conversation_history)

    # 5. Добавляем ответ AI в историю и сохраняем
    bot_msg_dict = {"role": "assistant", "content": bot_reply}
    context_manager.save_context(user_id, bot_msg_dict)

    # 6. Отправляем ответ пользователю
    await message.answer(bot_reply)
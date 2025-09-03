import logging
from deepseek import DeepSeekClient
from app.config import Config

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self, api_key: str):
        self.client = DeepSeekClient(api_key=api_key)
        self.model_name = "deepseek-chat"

    async def generate_response(self, conversation_history: list[dict]) -> str:
        """
        Отправляет запрос к DeepSeek API и возвращает ответ.
        Args:
            conversation_history: История диалога в формате [{"role": "user", "content": "..."}, ...]
        Returns:
            str: Текст ответа от AI
        """
        try:
            # Добавляем системный промпт в начало каждого запроса
            messages = [Config.SYSTEM_PROMPT] + conversation_history

            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=500,
                temperature=0.9,  # Делает ответы более творческими
                stream=False
            )
            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Ошибка при запросе к DeepSeek API: {e}")
            return "Извини, я немного запуталась. Можешь повторить?"
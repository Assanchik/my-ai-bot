import json
import redis
from app.config import Config

class ContextManager:
    def __init__(self, redis_url: str):
        self.redis_client = redis.from_url(redis_url, decode_responses=True)

    def _get_key(self, user_id: int) -> str:
        return f"user:{user_id}:context"

    def get_context(self, user_id: int, max_length: int = 10) -> list[dict]:
        """
        Получает историю диалога для пользователя из Redis.
        """
        key = self._get_key(user_id)
        data = self.redis_client.get(key)
        if data:
            return json.loads(data)[-max_length:]  # Возвращаем последние N сообщений
        return []

    def save_context(self, user_id: int, message: dict, max_length: int = 20):
        """
        Сохраняет сообщение в историю диалога пользователя.
        """
        key = self._get_key(user_id)
        current_context = self.get_context(user_id, max_length=100)  # Достаем весь контекст
        current_context.append(message)

        # Обрезаем контекст до максимальной длины
        if len(current_context) > max_length:
            current_context = current_context[-max_length:]

        # Сохраняем обратно в Redis с TTL (например, 7 дней)
        self.redis_client.setex(key, 60 * 60 * 24 * 7, json.dumps(current_context))

    def clear_context(self, user_id: int):
        """Очищает историю диалога для пользователя."""
        key = self._get_key(user_id)
        self.redis_client.delete(key)
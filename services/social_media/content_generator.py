# Сервис генерации контента для социальных сетей
# Интеграция с AI сервисами для создания постов и контент-планов

import logging
from typing import Optional, Dict, Any
from services.ai_service.gpt_client import GPTClient

logger = logging.getLogger(__name__)

class ContentGenerator:
    """Сервис для генерации контента через AI"""
    
    def __init__(self, gpt_client: GPTClient):
        self.gpt_client = gpt_client
    
    async def generate_post(self, theme: str, knowledge_base: str = "", user_request: str = "") -> str:
        """
        Генерация поста для социальных сетей
        
        Args:
            theme: Тема поста
            knowledge_base: База знаний о заведении
            user_request: Дополнительные пожелания пользователя
            
        Returns:
            Сгенерированный текст поста
        """
        try:
            return await self.gpt_client.generate_restaurant_post(
                theme=theme,
                knowledge_base=knowledge_base,
                user_request=user_request
            )
        except Exception as e:
            logger.error(f"Ошибка генерации поста: {e}")
            return self._get_fallback_post(theme)
    
    async def generate_content_plan(self, knowledge_base: str = "", period: str = "неделя") -> str:
        """
        Генерация контент-плана
        
        Args:
            knowledge_base: База знаний о заведении
            period: Период планирования
            
        Returns:
            Сгенерированный контент-план
        """
        try:
            return await self.gpt_client.generate_content_plan(
                knowledge_base=knowledge_base,
                period=period
            )
        except Exception as e:
            logger.error(f"Ошибка генерации контент-плана: {e}")
            return self._get_fallback_content_plan(period)
    
    def _get_fallback_post(self, theme: str) -> str:
        """Fallback пост при ошибке генерации"""
        return f"""
🍽️ **{theme}**

Приглашаем вас попробовать наше новое блюдо!

📍 Адрес: [Укажите адрес]
📞 Телефон: [Укажите телефон]
🕒 Время работы: [Укажите время]

#ресторан #кафе #{theme.lower().replace(' ', '')} #вкусно #еда
"""
    
    def _get_fallback_content_plan(self, period: str) -> str:
        """Fallback контент-план при ошибке генерации"""
        return f"""
📋 **Контент-план на {period}**

Понедельник: Новые блюда
Вторник: Атмосфера заведения
Среда: Акции и скидки
Четверг: Отзывы клиентов
Пятница: Выходные предложения
Суббота: События и мероприятия
Воскресенье: Итоги недели

#контентплан #ресторан #соцсети
"""
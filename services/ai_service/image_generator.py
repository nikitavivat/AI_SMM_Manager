# Сервис генерации изображений
# Интеграция с DALL-E для создания изображений к постам

import aiohttp
import logging
import os
import time
import base64
from typing import Optional
from services.ai_service.gpt_client import GPTClient

logger = logging.getLogger(__name__)

class ImageGenerator:
    """Сервис для генерации изображений через DALL-E"""
    
    def __init__(self, gpt_client: GPTClient):
        self.gpt_client = gpt_client
        self.api_url = "https://api.openai.com/v1/images/generations"
        self.generated_images_dir = "storage/generated_images"
        
        # Создаем директорию для изображений
        os.makedirs(self.generated_images_dir, exist_ok=True)
    
    async def generate_image(self, prompt: str, user_id: int, post_id: str = None) -> Optional[str]:
        """
        Генерация изображения по промпту
        
        Args:
            prompt: Промпт для генерации изображения
            user_id: ID пользователя
            post_id: ID поста (опционально)
            
        Returns:
            Путь к сгенерированному изображению или None при ошибке
        """
        try:
            # Создаем уникальное имя файла
            filename = f"image_{user_id}_{post_id or 'temp'}_{int(time.time())}.png"
            file_path = os.path.join(self.generated_images_dir, filename)
            
            # Генерируем изображение через DALL-E
            image_url = await self._generate_with_dalle(prompt)
            
            if image_url:
                # Скачиваем изображение
                success = await self._download_image(image_url, file_path)
                if success:
                    # Возвращаем абсолютный путь
                    absolute_path = os.path.abspath(file_path)
                    logger.info(f"Изображение сгенерировано: {absolute_path}")
                    return absolute_path
                else:
                    logger.error(f"Ошибка скачивания изображения: {image_url}")
                    return None
            else:
                logger.error(f"Ошибка генерации изображения для промпта: {prompt}")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка генерации изображения: {e}")
            return None
    
    async def _generate_with_dalle(self, prompt: str) -> Optional[str]:
        """Генерация изображения через DALL-E API"""
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.gpt_client.api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": "dall-e-3",
                    "prompt": prompt,
                    "n": 1,
                    "size": "1024x1024",
                    "quality": "standard",
                    "style": "natural"
                }
                
                async with session.post(self.api_url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('data') and len(result['data']) > 0:
                            return result['data'][0]['url']
                        else:
                            logger.error(f"Пустой ответ от DALL-E API: {result}")
                            return None
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка DALL-E API: {response.status} - {error_text}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка при обращении к DALL-E API: {e}")
            return None
    
    async def _download_image(self, image_url: str, file_path: str) -> bool:
        """Скачивание изображения по URL"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as response:
                    if response.status == 200:
                        with open(file_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(8192):
                                f.write(chunk)
                        return True
                    else:
                        logger.error(f"Ошибка скачивания изображения: {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Ошибка скачивания изображения: {e}")
            return False
    
    async def generate_images_for_content_plan(self, content_plan: dict, user_id: int) -> dict:
        """
        Генерация изображений для всего контент-плана
        
        Args:
            content_plan: Контент-план с постами
            user_id: ID пользователя
            
        Returns:
            Обновленный контент-план с путями к изображениям
        """
        try:
            updated_plan = content_plan.copy()
            
            for i, post in enumerate(updated_plan.get('posts', [])):
                photo_prompt = post.get('photo_prompt', '')
                if photo_prompt:
                    # Генерируем изображение
                    image_path = await self.generate_image(
                        prompt=photo_prompt,
                        user_id=user_id,
                        post_id=f"plan_{i}"
                    )
                    
                    if image_path:
                        post['photo_path'] = image_path
                        logger.info(f"Изображение сгенерировано для поста {i}: {image_path}")
                    else:
                        logger.warning(f"Не удалось сгенерировать изображение для поста {i}")
                        post['photo_path'] = ""
                else:
                    post['photo_path'] = ""
            
            return updated_plan
            
        except Exception as e:
            logger.error(f"Ошибка генерации изображений для контент-плана: {e}")
            return content_plan
    
    def cleanup_old_images(self, days_old: int = 30):
        """Очистка старых изображений"""
        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (days_old * 24 * 60 * 60)
            
            for filename in os.listdir(self.generated_images_dir):
                file_path = os.path.join(self.generated_images_dir, filename)
                if os.path.isfile(file_path):
                    file_time = os.path.getmtime(file_path)
                    if file_time < cutoff_time:
                        os.remove(file_path)
                        logger.info(f"Удален старый файл изображения: {filename}")
                        
        except Exception as e:
            logger.error(f"Ошибка очистки старых изображений: {e}")

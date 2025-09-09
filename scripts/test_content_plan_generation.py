#!/usr/bin/env python3
"""
Тестовый скрипт для генерации контент-плана с изображениями
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем корневую директорию в путь
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.database.database_manager import DatabaseFacade
from services.ai_service.gpt_client import GPTClient
from services.content_planning.content_plan_service import ContentPlanService

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_content_plan_generation():
    """Тестирование генерации контент-плана с изображениями"""
    
    try:
        # Подключение к базе данных
        db = DatabaseFacade("postgresql://aismm_app:aismm_secure_password_2024@localhost:5432/aismm_db")
        logger.info("Подключение к базе данных установлено")
        
        # Инициализация GPT клиента
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            logger.error("OPENAI_API_KEY не найден в переменных окружения")
            return False
        
        gpt_client = GPTClient(api_key)
        
        # Инициализация сервиса контент-планирования
        content_plan_service = ContentPlanService(gpt_client, db)
        
        # Получаем пользователя NVivat
        user = db.users.get_user_by_username("NVivat")
        if not user:
            logger.error("Пользователь NVivat не найден")
            return False
        
        user_id = user['id']
        logger.info(f"Найден пользователь: NVivat (ID: {user_id})")
        
        # Генерируем контент-план на 2 дня для тестирования
        selected_days = ['Понедельник', 'Вторник']
        logger.info(f"Генерируем контент-план на дни: {selected_days}")
        
        result = await content_plan_service.generate_weekly_content_plan(user_id, selected_days)
        
        if result['success']:
            logger.info("✅ Контент-план успешно сгенерирован!")
            logger.info(f"Plan ID: {result['plan_id']}")
            
            # Проверяем сгенерированные изображения
            content_plan = result['content_plan']
            posts = content_plan.get('posts', [])
            
            logger.info(f"📊 Статистика:")
            logger.info(f"   - Количество постов: {len(posts)}")
            
            images_found = 0
            for i, post in enumerate(posts):
                photo_path = post.get('photo_path', '')
                if photo_path and os.path.exists(photo_path):
                    images_found += 1
                    logger.info(f"   ✅ Пост {i+1}: изображение найдено - {photo_path}")
                else:
                    logger.warning(f"   ❌ Пост {i+1}: изображение не найдено - {photo_path}")
            
            logger.info(f"   - Изображений найдено: {images_found}/{len(posts)}")
            
            # Тестируем Excel экспорт
            logger.info("📋 Тестируем Excel экспорт...")
            excel_path = content_plan_service.export_to_excel(user_id)
            if excel_path and os.path.exists(excel_path):
                logger.info(f"✅ Excel файл создан: {excel_path}")
            else:
                logger.error("❌ Ошибка создания Excel файла")
            
            return True
        else:
            logger.error(f"❌ Ошибка генерации контент-плана: {result.get('error', 'Неизвестная ошибка')}")
            return False
            
    except Exception as e:
        logger.error(f"Ошибка тестирования: {e}")
        return False
    finally:
        if 'db' in locals():
            db.close()

def main():
    """Основная функция"""
    print("🧪 Тестирование генерации контент-плана с изображениями")
    print("=" * 60)
    
    success = asyncio.run(test_content_plan_generation())
    
    if success:
        print("\n✅ Тестирование завершено успешно!")
        print("📋 Проверьте:")
        print("   1. Созданные изображения в storage/generated_images/")
        print("   2. Контент-план в storage/content_plans/")
        print("   3. Excel файл с информацией об изображениях")
    else:
        print("\n❌ Тестирование завершилось с ошибками")
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Тестовый скрипт для проверки путей к изображениям
"""

import os
import sys
import json
import logging
from pathlib import Path

# Добавляем корневую директорию в путь
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.database.database_manager import DatabaseFacade

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_image_paths():
    """Тестирование путей к изображениям"""
    
    try:
        # Подключение к базе данных
        db = DatabaseFacade("postgresql://aismm_app:aismm_secure_password_2024@localhost:5432/aismm_db")
        logger.info("Подключение к базе данных установлено")
        
        # Получаем пользователя NVivat
        user = db.users.get_user_by_username("NVivat")
        if not user:
            logger.error("Пользователь NVivat не найден")
            return False
        
        user_id = user['id']
        logger.info(f"Найден пользователь: NVivat (ID: {user_id})")
        
        # Проверяем запланированные посты
        posts = db.scheduled_posts.get_user_scheduled_posts(user_id)
        logger.info(f"Найдено запланированных постов: {len(posts)}")
        
        for post in posts:
            photo_path = post.get('photo_path', '')
            logger.info(f"Пост {post['id']}: photo_path = '{photo_path}'")
            
            if photo_path:
                if os.path.isabs(photo_path):
                    logger.info(f"  ✅ Абсолютный путь")
                else:
                    logger.info(f"  ⚠️  Относительный путь")
                
                if os.path.exists(photo_path):
                    logger.info(f"  ✅ Файл существует")
                else:
                    logger.warning(f"  ❌ Файл не найден")
            else:
                logger.info(f"  ⚠️  Путь к фото не указан")
        
        # Проверяем контент-планы
        content_plans_dir = Path("storage/content_plans")
        if content_plans_dir.exists():
            plan_files = [f for f in content_plans_dir.glob(f"plan_{user_id}_*")]
            logger.info(f"Найдено файлов контент-планов: {len(plan_files)}")
            
            for plan_file in plan_files:
                logger.info(f"Контент-план: {plan_file.name}")
                try:
                    with open(plan_file, 'r', encoding='utf-8') as f:
                        content_plan = json.load(f)
                    
                    posts = content_plan.get('posts', [])
                    logger.info(f"  Постов в плане: {len(posts)}")
                    
                    for i, post in enumerate(posts):
                        photo_path = post.get('photo_path', '')
                        logger.info(f"    Пост {i+1}: photo_path = '{photo_path}'")
                        
                        if photo_path:
                            if os.path.isabs(photo_path):
                                logger.info(f"      ✅ Абсолютный путь")
                            else:
                                logger.info(f"      ⚠️  Относительный путь")
                            
                            if os.path.exists(photo_path):
                                logger.info(f"      ✅ Файл существует")
                            else:
                                logger.warning(f"      ❌ Файл не найден")
                        else:
                            logger.info(f"      ⚠️  Путь к фото не указан")
                            
                except Exception as e:
                    logger.error(f"Ошибка чтения файла {plan_file}: {e}")
        
        # Проверяем сгенерированные изображения
        generated_images_dir = Path("storage/generated_images")
        if generated_images_dir.exists():
            image_files = [f for f in generated_images_dir.glob(f"image_{user_id}_*")]
            logger.info(f"Найдено сгенерированных изображений: {len(image_files)}")
            
            for image_file in image_files:
                logger.info(f"  Изображение: {image_file.name}")
                logger.info(f"    Путь: {image_file.absolute()}")
                logger.info(f"    Размер: {image_file.stat().st_size} байт")
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка тестирования: {e}")
        return False
    finally:
        if 'db' in locals():
            db.close()

def main():
    """Основная функция"""
    print("🔍 Проверка путей к изображениям")
    print("=" * 50)
    
    success = test_image_paths()
    
    if success:
        print("\n✅ Проверка завершена!")
    else:
        print("\n❌ Проверка завершилась с ошибками")
        sys.exit(1)

if __name__ == "__main__":
    main()

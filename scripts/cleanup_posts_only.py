#!/usr/bin/env python3
"""
Скрипт для очистки только постов и контент-планов пользователя
"""

import os
import sys
import logging
from pathlib import Path

# Добавляем корневую директорию в путь
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.database.database_manager import DatabaseFacade

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def cleanup_posts_and_plans(username: str):
    """Очистка только постов и контент-планов пользователя"""
    
    # Подключение к базе данных
    try:
        db = DatabaseFacade("postgresql://aismm_app:aismm_secure_password_2024@localhost:5432/aismm_db")
        logger.info("Подключение к базе данных установлено")
    except Exception as e:
        logger.error(f"Ошибка подключения к базе данных: {e}")
        return False
    
    try:
        # Получаем пользователя по username
        user = db.users.get_user_by_username(username)
        if not user:
            logger.error(f"Пользователь с ником '{username}' не найден")
            return False
        
        user_id = user['id']
        logger.info(f"Найден пользователь: {username} (ID: {user_id})")
        
        # 1. Удаляем все запланированные посты пользователя
        logger.info("Удаляем запланированные посты...")
        posts = db.scheduled_posts.get_user_scheduled_posts(user_id)
        deleted_posts = 0
        
        for post in posts:
            try:
                if db.scheduled_posts.delete_scheduled_post(post['id']):
                    deleted_posts += 1
                    logger.info(f"Удален пост {post['id']}")
            except Exception as e:
                logger.error(f"Ошибка удаления поста {post['id']}: {e}")
        
        logger.info(f"Удалено постов: {deleted_posts}")
        
        # 2. Удаляем контент-планы из файловой системы
        logger.info("Удаляем контент-планы...")
        content_plans_dir = Path("storage/content_plans")
        content_plan_photos_dir = Path("storage/content_plan_photos")
        generated_images_dir = Path("storage/generated_images")
        
        deleted_plans = 0
        deleted_photos = 0
        
        # Удаляем файлы контент-планов
        if content_plans_dir.exists():
            for plan_file in content_plans_dir.glob(f"plan_{user_id}_*"):
                try:
                    plan_file.unlink()
                    deleted_plans += 1
                    logger.info(f"Удален контент-план: {plan_file.name}")
                except Exception as e:
                    logger.error(f"Ошибка удаления файла {plan_file}: {e}")
        
        # Удаляем фото контент-планов
        if content_plan_photos_dir.exists():
            for photo_file in content_plan_photos_dir.glob(f"*plan_{user_id}_*"):
                try:
                    photo_file.unlink()
                    deleted_photos += 1
                    logger.info(f"Удалено фото: {photo_file.name}")
                except Exception as e:
                    logger.error(f"Ошибка удаления фото {photo_file}: {e}")
        
        # Удаляем сгенерированные изображения
        if generated_images_dir.exists():
            for image_file in generated_images_dir.glob(f"image_{user_id}_*"):
                try:
                    image_file.unlink()
                    deleted_photos += 1
                    logger.info(f"Удалено изображение: {image_file.name}")
                except Exception as e:
                    logger.error(f"Ошибка удаления изображения {image_file}: {e}")
        
        logger.info(f"Удалено контент-планов: {deleted_plans}")
        logger.info(f"Удалено фото/изображений: {deleted_photos}")
        
        logger.info(f"✅ Очистка постов и контент-планов пользователя '{username}' завершена!")
        logger.info(f"📊 Статистика:")
        logger.info(f"   - Удалено постов: {deleted_posts}")
        logger.info(f"   - Удалено контент-планов: {deleted_plans}")
        logger.info(f"   - Удалено фото/изображений: {deleted_photos}")
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при очистке данных пользователя: {e}")
        return False
    finally:
        db.close()

def main():
    """Основная функция"""
    if len(sys.argv) != 2:
        print("Использование: python3 cleanup_posts_only.py <username>")
        print("Пример: python3 cleanup_posts_only.py NVivat")
        sys.exit(1)
    
    username = sys.argv[1]
    
    print(f"🧹 Начинаем очистку постов и контент-планов пользователя: {username}")
    print("⚠️  ВНИМАНИЕ: Это действие необратимо!")
    
    # Запрашиваем подтверждение
    confirm = input("Вы уверены, что хотите удалить посты и контент-планы? (yes/no): ")
    if confirm.lower() not in ['yes', 'y', 'да', 'д']:
        print("❌ Операция отменена")
        sys.exit(0)
    
    success = cleanup_posts_and_plans(username)
    
    if success:
        print("✅ Очистка завершена успешно!")
    else:
        print("❌ Ошибка при очистке данных")
        sys.exit(1)

if __name__ == "__main__":
    main()

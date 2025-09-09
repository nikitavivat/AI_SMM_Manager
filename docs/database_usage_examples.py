#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Примеры использования базы данных AI SMM Менеджера
Демонстрирует работу с пользователями, базами знаний, каналами и постами
"""

import os
import sys
from datetime import datetime, timedelta

# Добавление пути к модулям
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.database.database_manager import DatabaseFacade

def example_user_management():
    """Пример работы с пользователями"""
    print("=== Пример работы с пользователями ===")
    
    # Создание пользователя
    try:
        user_id = db.users.create_user("john_doe")
        print(f"✓ Создан пользователь с ID: {user_id}")
    except Exception as e:
        print(f"✗ Ошибка создания пользователя: {e}")
        return
    
    # Получение пользователя по ID
    user = db.users.get_user_by_id(user_id)
    if user:
        print(f"✓ Получен пользователь: {user['username']}")
        print(f"  - Пробный период: {user['trial_used']}")
        print(f"  - Оплачен: {user['is_paid']}")
        print(f"  - Telegram каналов: {user['telegram_channels_count']}")
    
    # Обновление статуса пробного периода
    if db.users.update_trial_status(user_id, True):
        print("✓ Статус пробного периода обновлен")
    
    # Обновление статуса оплаты
    if db.users.update_payment_status(user_id, True, 999.00):
        print("✓ Статус оплаты обновлен")
    
    # Обновление подключений
    if db.users.update_vk_connection(user_id, True):
        print("✓ VK подключен")
    
    if db.users.update_instagram_connection(user_id, True):
        print("✓ Instagram подключен")
    
    # Обновление безопасного режима
    if db.users.update_safe_mode(user_id, False):
        print("✓ Безопасный режим отключен")
    
    # Получение обновленного пользователя
    updated_user = db.users.get_user_by_id(user_id)
    if updated_user:
        print(f"✓ Обновленный пользователь:")
        print(f"  - Пробный период: {updated_user['trial_used']}")
        print(f"  - Оплачен: {updated_user['is_paid']}")
        print(f"  - VK: {updated_user['vk_connected']}")
        print(f"  - Instagram: {updated_user['instagram_connected']}")
        print(f"  - Безопасный режим: {updated_user['safe_mode']}")
        print(f"  - Всего заплачено: {updated_user['total_paid']}")

def example_knowledge_base():
    """Пример работы с базой знаний"""
    print("\n=== Пример работы с базой знаний ===")
    
    # Создание пользователя для примера
    try:
        user_id = db.users.create_user("knowledge_user")
        print(f"✓ Создан пользователь для базы знаний: {user_id}")
    except Exception as e:
        print(f"✗ Ошибка создания пользователя: {e}")
        return
    
    # Создание базы знаний
    knowledge_text = """
    Компания "ТехноСофт" - ведущий разработчик программного обеспечения.
    
    Сфера деятельности:
    - Разработка веб-приложений
    - Мобильные приложения
    - Искусственный интеллект
    - Облачные решения
    
    Целевая аудитория:
    - IT компании
    - Стартапы
    - Корпоративные клиенты
    
    Тон общения: Профессиональный, инновационный, дружелюбный
    
    Ключевые преимущества:
    - 10+ лет опыта
    - Команда экспертов
    - Современные технологии
    - Поддержка 24/7
    """
    
    try:
        kb_id = db.knowledge_bases.create_knowledge_base(user_id, knowledge_text)
        print(f"✓ Создана база знаний с ID: {kb_id}")
    except Exception as e:
        print(f"✗ Ошибка создания базы знаний: {e}")
        return
    
    # Получение базы знаний
    kb = db.knowledge_bases.get_knowledge_base(user_id)
    if kb:
        print(f"✓ Получена база знаний:")
        print(f"  - ID: {kb['id']}")
        print(f"  - Текст: {kb['knowledge_text'][:100]}...")
        print(f"  - Создана: {kb['created_at']}")
    
    # Обновление базы знаний
    updated_text = knowledge_text + "\n\nНовые услуги:\n- Консалтинг по цифровой трансформации\n- Обучение персонала"
    
    if db.knowledge_bases.update_knowledge_base(user_id, updated_text):
        print("✓ База знаний обновлена")
    
    # Получение обновленной базы знаний
    updated_kb = db.knowledge_bases.get_knowledge_base(user_id)
    if updated_kb:
        print(f"✓ Обновленная база знаний:")
        print(f"  - Текст: {updated_kb['knowledge_text'][:100]}...")
        print(f"  - Обновлена: {updated_kb['updated_at']}")

def example_telegram_channels():
    """Пример работы с Telegram каналами"""
    print("\n=== Пример работы с Telegram каналами ===")
    
    # Создание пользователя для примера
    try:
        user_id = db.users.create_user("channel_user")
        print(f"✓ Создан пользователь для каналов: {user_id}")
    except Exception as e:
        print(f"✗ Ошибка создания пользователя: {e}")
        return
    
    # Создание записи каналов
    channel_ids = [123456789, 987654321, 555666777]
    try:
        tc_id = db.telegram_channels.create_telegram_channels(user_id, channel_ids)
        print(f"✓ Создана запись каналов с ID: {tc_id}")
    except Exception as e:
        print(f"✗ Ошибка создания записи каналов: {e}")
        return
    
    # Получение каналов
    channels = db.telegram_channels.get_telegram_channels(user_id)
    if channels:
        print(f"✓ Получены каналы:")
        print(f"  - ID записи: {channels['id']}")
        print(f"  - Каналы: {channels['channel_ids']}")
        print(f"  - Количество: {len(channels['channel_ids'])}")
    
    # Добавление нового канала
    new_channel_id = 111222333
    if db.telegram_channels.add_telegram_channel(user_id, new_channel_id):
        print(f"✓ Добавлен новый канал: {new_channel_id}")
    
    # Получение обновленных каналов
    updated_channels = db.telegram_channels.get_telegram_channels(user_id)
    if updated_channels:
        print(f"✓ Обновленные каналы:")
        print(f"  - Каналы: {updated_channels['channel_ids']}")
        print(f"  - Количество: {len(updated_channels['channel_ids'])}")
    
    # Удаление канала
    if db.telegram_channels.remove_telegram_channel(user_id, 123456789):
        print("✓ Удален канал: 123456789")
    
    # Получение финальных каналов
    final_channels = db.telegram_channels.get_telegram_channels(user_id)
    if final_channels:
        print(f"✓ Финальные каналы:")
        print(f"  - Каналы: {final_channels['channel_ids']}")
        print(f"  - Количество: {len(final_channels['channel_ids'])}")
    
    # Проверка счетчика в таблице пользователей
    user = db.users.get_user_by_id(user_id)
    if user:
        print(f"✓ Счетчик каналов в таблице пользователей: {user['telegram_channels_count']}")

def example_scheduled_posts():
    """Пример работы с запланированными постами"""
    print("\n=== Пример работы с запланированными постами ===")
    
    # Создание пользователя для примера
    try:
        user_id = db.users.create_user("post_user")
        print(f"✓ Создан пользователь для постов: {user_id}")
    except Exception as e:
        print(f"✗ Ошибка создания пользователя: {e}")
        return
    
    # Создание постов на разное время
    posts_data = [
        {
            'datetime': datetime.now() + timedelta(hours=1),
            'text': 'Первый пост: Доброе утро! ☀️',
            'photo': '/photos/morning.jpg'
        },
        {
            'datetime': datetime.now() + timedelta(hours=3),
            'text': 'Второй пост: Время обеда! 🍕',
            'photo': None
        },
        {
            'datetime': datetime.now() + timedelta(hours=6),
            'text': 'Третий пост: Вечерний обзор дня 📊',
            'photo': '/photos/evening.jpg'
        }
    ]
    
    created_posts = []
    for post_data in posts_data:
        try:
            post_id = db.scheduled_posts.create_scheduled_post(
                user_id, 
                post_data['datetime'], 
                post_data['text'], 
                post_data['photo']
            )
            created_posts.append(post_id)
            print(f"✓ Создан пост с ID: {post_id}")
        except Exception as e:
            print(f"✗ Ошибка создания поста: {e}")
    
    # Получение всех постов пользователя
    user_posts = db.scheduled_posts.get_user_scheduled_posts(user_id)
    if user_posts:
        print(f"✓ Получены посты пользователя:")
        for post in user_posts:
            print(f"  - ID: {post['id']}")
            print(f"    Время: {post['scheduled_datetime']}")
            print(f"    Текст: {post['post_text'][:30]}...")
            print(f"    Фото: {post['photo_path'] or 'Нет'}")
            print(f"    Статус: {post['status']}")
    
    # Получение постов для отправки
    posts_to_send = db.scheduled_posts.get_posts_to_send()
    if posts_to_send:
        print(f"✓ Посты для отправки: {len(posts_to_send)}")
    else:
        print("✓ Постов для отправки нет")
    
    # Обновление статуса поста
    if created_posts:
        post_id = created_posts[0]
        if db.scheduled_posts.update_post_status(post_id, 'sent'):
            print(f"✓ Статус поста {post_id} обновлен на 'sent'")
    
    # Обновление текста поста
    if len(created_posts) > 1:
        post_id = created_posts[1]
        new_text = "Обновленный текст поста! 🎉"
        if db.scheduled_posts.update_post_text(post_id, new_text):
            print(f"✓ Текст поста {post_id} обновлен")
    
    # Обновление времени отправки
    if len(created_posts) > 2:
        post_id = created_posts[2]
        new_time = datetime.now() + timedelta(hours=8)
        if db.scheduled_posts.update_post_schedule(post_id, new_time):
            print(f"✓ Время поста {post_id} обновлено")
    
    # Получение обновленных постов
    updated_posts = db.scheduled_posts.get_user_scheduled_posts(user_id)
    if updated_posts:
        print(f"✓ Обновленные посты:")
        for post in updated_posts:
            print(f"  - ID: {post['id']}")
            print(f"    Время: {post['scheduled_datetime']}")
            print(f"    Текст: {post['post_text'][:30]}...")
            print(f"    Статус: {post['status']}")

def example_analytics():
    """Пример работы с аналитикой"""
    print("\n=== Пример работы с аналитикой ===")
    
    # Создание пользователя для примера
    try:
        user_id = db.users.create_user("analytics_user")
        print(f"✓ Создан пользователь для аналитики: {user_id}")
    except Exception as e:
        print(f"✗ Ошибка создания пользователя: {e}")
        return
    
    # Создание базы знаний
    try:
        db.knowledge_bases.create_knowledge_base(user_id, "Тестовая база знаний для аналитики")
        print("✓ Создана база знаний")
    except Exception as e:
        print(f"✗ Ошибка создания базы знаний: {e}")
    
    # Добавление каналов
    try:
        db.telegram_channels.add_telegram_channel(user_id, 111111111)
        db.telegram_channels.add_telegram_channel(user_id, 222222222)
        print("✓ Добавлены каналы")
    except Exception as e:
        print(f"✗ Ошибка добавления каналов: {e}")
    
    # Создание постов
    try:
        db.scheduled_posts.create_scheduled_post(
            user_id, 
            datetime.now() + timedelta(hours=1), 
            "Тестовый пост 1", 
            None
        )
        db.scheduled_posts.create_scheduled_post(
            user_id, 
            datetime.now() + timedelta(hours=2), 
            "Тестовый пост 2", 
            "/photos/test.jpg"
        )
        print("✓ Созданы тестовые посты")
    except Exception as e:
        print(f"✗ Ошибка создания постов: {e}")
    
    # Получение статистики пользователя
    stats = db.analytics.get_user_statistics(user_id)
    if stats:
        print(f"✓ Статистика пользователя:")
        print(f"  - Всего постов: {stats['total_posts']}")
        print(f"  - Отправлено: {stats['sent_posts']}")
        print(f"  - Ошибок: {stats['failed_posts']}")
        print(f"  - Ожидает: {stats['pending_posts']}")
        print(f"  - Каналов: {stats['total_channels']}")
        print(f"  - Всего заплачено: {stats['total_paid']}")
        print(f"  - Дней с последнего платежа: {stats['days_since_last_payment']}")
    
    # Получение постов по статусу
    pending_posts = db.analytics.get_posts_by_status('pending')
    if pending_posts:
        print(f"✓ Посты со статусом 'pending': {len(pending_posts)}")
        for post in pending_posts:
            print(f"  - ID: {post['id']}, Пользователь: {post['username']}")
    
    # Получение пользователей с истекшей подпиской
    expired_users = db.analytics.get_expired_users(30)
    if expired_users:
        print(f"✓ Пользователи с истекшей подпиской: {len(expired_users)}")
        for user in expired_users:
            print(f"  - ID: {user['id']}, Username: {user['username']}")
    else:
        print("✓ Пользователей с истекшей подпиской нет")

def example_views():
    """Пример работы с представлениями"""
    print("\n=== Пример работы с представлениями ===")
    
    # Получение полной информации о пользователе
    try:
        # Создание тестового пользователя
        user_id = db.users.create_user("view_user")
        print(f"✓ Создан пользователь для представлений: {user_id}")
        
        # Добавление данных
        db.knowledge_bases.create_knowledge_base(user_id, "Тестовая база знаний")
        db.telegram_channels.add_telegram_channel(user_id, 999999999)
        db.scheduled_posts.create_scheduled_post(
            user_id, 
            datetime.now() + timedelta(hours=1), 
            "Тестовый пост для представления", 
            None
        )
        
        # Получение полной информации через представление
        result = db.db_manager.execute_query("SELECT * FROM user_full_info WHERE id = %s", (user_id,))
        if result:
            user_info = result[0]
            print(f"✓ Полная информация о пользователе:")
            print(f"  - ID: {user_info['id']}")
            print(f"  - Username: {user_info['username']}")
            print(f"  - База знаний: {user_info['knowledge_base'][:50]}...")
            print(f"  - Telegram каналы: {user_info['telegram_channels']}")
            print(f"  - Всего постов: {user_info['total_scheduled_posts']}")
            print(f"  - Ожидающих постов: {user_info['pending_posts']}")
        
        # Получение постов, готовых к отправке
        result = db.db_manager.execute_query("SELECT * FROM posts_ready_to_send")
        if result:
            print(f"✓ Посты, готовые к отправке: {len(result)}")
            for post in result:
                print(f"  - ID: {post['id']}, Пользователь: {post['username']}")
                print(f"    Текст: {post['post_text'][:30]}...")
        else:
            print("✓ Постов, готовых к отправке, нет")
            
    except Exception as e:
        print(f"✗ Ошибка работы с представлениями: {e}")

def main():
    """Основная функция с примерами"""
    global db
    
    print("🚀 Примеры использования базы данных AI SMM Менеджера")
    print("=" * 60)
    
    # Подключение к базе данных
    connection_string = "postgresql://aismm_app:aismm_secure_password_2024@localhost:5432/aismm_db"
    
    try:
        db = DatabaseFacade(connection_string)
        print("✓ Подключение к базе данных установлено")
    except Exception as e:
        print(f"✗ Ошибка подключения к базе данных: {e}")
        print("Убедитесь, что:")
        print("1. PostgreSQL запущен")
        print("2. База данных 'aismm_db' создана")
        print("3. Пользователь 'aismm_app' существует")
        print("4. Скрипт setup_database.py выполнен")
        return
    
    try:
        # Примеры работы с различными компонентами
        example_user_management()
        example_knowledge_base()
        example_telegram_channels()
        example_scheduled_posts()
        example_analytics()
        example_views()
        
        print("\n" + "=" * 60)
        print("✅ Все примеры выполнены успешно!")
        
    except Exception as e:
        print(f"\n❌ Ошибка выполнения примеров: {e}")
    
    finally:
        # Закрытие соединения
        db.close()
        print("✓ Соединение с базой данных закрыто")

if __name__ == "__main__":
    main()

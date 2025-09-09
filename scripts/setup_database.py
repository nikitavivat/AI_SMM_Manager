#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт настройки базы данных AI SMM Менеджера
Создает базу данных, таблицы, функции и индексы
"""

import os
import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_connection_params():
    """Получение параметров подключения к PostgreSQL"""
    # Попытка получить из переменных окружения
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')
    user = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', '')
    database = os.getenv('DB_NAME', 'postgres')
    
    return {
        'host': host,
        'port': port,
        'user': user,
        'password': password,
        'database': database
    }

def create_database():
    """Создание базы данных AI SMM Менеджера"""
    params = get_connection_params()
    
    try:
        # Подключение к postgres для создания новой БД
        conn = psycopg2.connect(
            host=params['host'],
            port=params['port'],
            user=params['user'],
            password=params['password'],
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        with conn.cursor() as cursor:
            # Проверка существования базы данных
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'aismm_db'")
            exists = cursor.fetchone()
            
            if not exists:
                logger.info("Создание базы данных 'aismm_db'...")
                cursor.execute("CREATE DATABASE aismm_db OWNER postgres")
                logger.info("База данных 'aismm_db' успешно создана")
            else:
                logger.info("База данных 'aismm_db' уже существует")
        
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"Ошибка создания базы данных: {e}")
        return False

def create_user():
    """Создание пользователя для приложения"""
    params = get_connection_params()
    
    try:
        # Подключение к postgres
        conn = psycopg2.connect(
            host=params['host'],
            port=params['port'],
            user=params['user'],
            password=params['password'],
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        with conn.cursor() as cursor:
            # Проверка существования пользователя
            cursor.execute("SELECT 1 FROM pg_user WHERE usename = 'aismm_app'")
            exists = cursor.fetchone()
            
            if not exists:
                logger.info("Создание пользователя 'aismm_app'...")
                cursor.execute("CREATE USER aismm_app WITH PASSWORD 'aismm_secure_password_2024'")
                logger.info("Пользователь 'aismm_app' успешно создан")
            else:
                logger.info("Пользователь 'aismm_app' уже существует")
        
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"Ошибка создания пользователя: {e}")
        return False

def execute_sql_file(conn, file_path):
    """Выполнение SQL файла"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()
        
        # Разделение на отдельные команды
        commands = sql_content.split(';')
        
        with conn.cursor() as cursor:
            for command in commands:
                command = command.strip()
                if command and not command.startswith('--'):
                    try:
                        cursor.execute(command)
                        logger.debug(f"Выполнена команда: {command[:50]}...")
                    except Exception as e:
                        logger.warning(f"Ошибка выполнения команды: {e}")
                        logger.debug(f"Проблемная команда: {command}")
        
        conn.commit()
        return True
        
    except Exception as e:
        logger.error(f"Ошибка выполнения SQL файла {file_path}: {e}")
        conn.rollback()
        return False

def setup_database():
    """Основная настройка базы данных"""
    params = get_connection_params()
    
    try:
        # Подключение к созданной базе данных
        conn = psycopg2.connect(
            host=params['host'],
            port=params['port'],
            user=params['user'],
            password=params['password'],
            database='aismm_db'
        )
        
        logger.info("Подключение к базе данных 'aismm_db' установлено")
        
        # Выполнение SQL файла со схемой
        schema_file = os.path.join(os.path.dirname(__file__), '..', 'docs', 'database_schema.sql')
        
        if os.path.exists(schema_file):
            logger.info("Выполнение схемы базы данных...")
            if execute_sql_file(conn, schema_file):
                logger.info("Схема базы данных успешно применена")
            else:
                logger.error("Ошибка применения схемы базы данных")
                return False
        else:
            logger.error(f"Файл схемы не найден: {schema_file}")
            return False
        
        # Предоставление прав пользователю приложения
        with conn.cursor() as cursor:
            logger.info("Настройка прав доступа...")
            
            # Права на выполнение функций
            cursor.execute("GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO aismm_app")
            
            # Права на таблицы
            cursor.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO aismm_app")
            
            # Права на последовательности
            cursor.execute("GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO aismm_app")
            
            # Права на представления
            cursor.execute("GRANT SELECT ON ALL TABLES IN SCHEMA public TO aismm_app")
            
            conn.commit()
            logger.info("Права доступа успешно настроены")
        
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"Ошибка настройки базы данных: {e}")
        return False

def create_test_data():
    """Создание тестовых данных"""
    params = get_connection_params()
    
    try:
        conn = psycopg2.connect(
            host=params['host'],
            port=params['port'],
            user=params['user'],
            password=params['password'],
            database='aismm_db'
        )
        
        with conn.cursor() as cursor:
            logger.info("Создание тестовых данных...")
            
            # Создание тестового пользователя
            cursor.execute("SELECT create_user('test_user')")
            user_id = cursor.fetchone()[0]
            logger.info(f"Создан тестовый пользователь с ID: {user_id}")
            
            # Создание базы знаний
            knowledge_text = """
            Тестовая база знаний для AI SMM Менеджера.
            
            Компания: Тестовая компания
            Сфера деятельности: Разработка программного обеспечения
            Целевая аудитория: IT специалисты, менеджеры проектов
            Тон общения: Профессиональный, дружелюбный
            Основные продукты: Веб-приложения, мобильные приложения
            
            Ключевые особенности:
            - Высокое качество кода
            - Современные технологии
            - Быстрая разработка
            - Поддержка 24/7
            """
            
            cursor.execute("SELECT create_knowledge_base(%s, %s)", (user_id, knowledge_text))
            kb_id = cursor.fetchone()[0]
            logger.info(f"Создана база знаний с ID: {kb_id}")
            
            # Добавление Telegram канала
            cursor.execute("SELECT add_telegram_channel(%s, %s)", (user_id, 123456789))
            logger.info("Добавлен тестовый Telegram канал")
            
            # Создание запланированного поста
            from datetime import datetime, timedelta
            scheduled_time = datetime.now() + timedelta(hours=1)
            post_text = "Тестовый пост от AI SMM Менеджера! 🚀"
            
            cursor.execute("SELECT create_scheduled_post(%s, %s, %s, %s)", 
                         (user_id, scheduled_time, post_text, None))
            post_id = cursor.fetchone()[0]
            logger.info(f"Создан тестовый пост с ID: {post_id}")
            
            conn.commit()
            logger.info("Тестовые данные успешно созданы")
        
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"Ошибка создания тестовых данных: {e}")
        return False

def verify_setup():
    """Проверка корректности настройки"""
    params = get_connection_params()
    
    try:
        conn = psycopg2.connect(
            host=params['host'],
            port=params['port'],
            user=params['user'],
            password=params['password'],
            database='aismm_db'
        )
        
        with conn.cursor() as cursor:
            logger.info("Проверка настройки базы данных...")
            
            # Проверка таблиц
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name
            """)
            tables = [row[0] for row in cursor.fetchall()]
            expected_tables = ['users', 'knowledge_bases', 'telegram_channels', 'scheduled_posts']
            
            for table in expected_tables:
                if table in tables:
                    logger.info(f"✓ Таблица '{table}' существует")
                else:
                    logger.error(f"✗ Таблица '{table}' не найдена")
            
            # Проверка функций
            cursor.execute("""
                SELECT routine_name 
                FROM information_schema.routines 
                WHERE routine_schema = 'public' 
                AND routine_type = 'FUNCTION'
                ORDER BY routine_name
            """)
            functions = [row[0] for row in cursor.fetchall()]
            expected_functions = ['create_user', 'get_user_by_id', 'create_knowledge_base']
            
            for func in expected_functions:
                if func in functions:
                    logger.info(f"✓ Функция '{func}' существует")
                else:
                    logger.error(f"✗ Функция '{func}' не найдена")
            
            # Проверка представлений
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.views 
                WHERE table_schema = 'public'
                ORDER BY table_name
            """)
            views = [row[0] for row in cursor.fetchall()]
            expected_views = ['user_full_info', 'posts_ready_to_send']
            
            for view in expected_views:
                if view in views:
                    logger.info(f"✓ Представление '{view}' существует")
                else:
                    logger.error(f"✗ Представление '{view}' не найдено")
            
            conn.close()
            return True
            
    except Exception as e:
        logger.error(f"Ошибка проверки настройки: {e}")
        return False

def main():
    """Основная функция"""
    logger.info("Начало настройки базы данных AI SMM Менеджера")
    
    # Создание базы данных
    if not create_database():
        logger.error("Не удалось создать базу данных")
        sys.exit(1)
    
    # Создание пользователя
    if not create_user():
        logger.error("Не удалось создать пользователя")
        sys.exit(1)
    
    # Настройка схемы
    if not setup_database():
        logger.error("Не удалось настроить схему базы данных")
        sys.exit(1)
    
    # Создание тестовых данных (опционально)
    create_test = input("Создать тестовые данные? (y/n): ").lower().strip()
    if create_test in ['y', 'yes', 'да']:
        if not create_test_data():
            logger.warning("Не удалось создать тестовые данные")
    
    # Проверка настройки
    if verify_setup():
        logger.info("✓ Настройка базы данных завершена успешно!")
    else:
        logger.error("✗ Настройка базы данных завершена с ошибками")
        sys.exit(1)

if __name__ == "__main__":
    main()

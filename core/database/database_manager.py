# Менеджер базы данных AI SMM Менеджера
# Безопасная работа с PostgreSQL через функции

import psycopg2
import psycopg2.extras
from psycopg2.extras import RealDictCursor
from typing import Dict, List, Optional, Any, Tuple
import logging
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Менеджер для безопасной работы с базой данных PostgreSQL"""
    
    def __init__(self, connection_string: str):
        """
        Инициализация менеджера БД
        
        Args:
            connection_string: Строка подключения к PostgreSQL
        """
        self.connection_string = connection_string
        self.connection = None
    
    def get_connection(self):
        """Получение соединения с базой данных"""
        try:
            if self.connection is None or self.connection.closed:
                self.connection = psycopg2.connect(
                    self.connection_string,
                    cursor_factory=RealDictCursor
                )
            return self.connection
        except Exception as e:
            logger.error(f"Ошибка подключения к БД: {e}")
            raise
    
    def close_connection(self):
        """Закрытие соединения с базой данных"""
        if self.connection and not self.connection.closed:
            self.connection.close()
            self.connection = None
    
    def execute_function(self, function_name: str, params: tuple = None) -> Any:
        """
        Безопасное выполнение функции PostgreSQL
        
        Args:
            function_name: Имя функции для выполнения
            params: Параметры функции
            
        Returns:
            Результат выполнения функции
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                if params:
                    cursor.callproc(function_name, params)
                else:
                    cursor.callproc(function_name)
                
                # Получение результата
                if cursor.description:
                    result = cursor.fetchall()
                    return result
                else:
                    return cursor.fetchone()
        except Exception as e:
            logger.error(f"Ошибка выполнения функции {function_name}: {e}")
            conn.rollback()
            raise
        finally:
            conn.commit()
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """
        Безопасное выполнение SQL запроса
        
        Args:
            query: SQL запрос
            params: Параметры запроса
            
        Returns:
            Список результатов
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                if cursor.description:
                    return cursor.fetchall()
                return []
        except Exception as e:
            logger.error(f"Ошибка выполнения запроса: {e}")
            conn.rollback()
            raise
        finally:
            conn.commit()

class UserManager:
    """Менеджер для работы с пользователями"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_user(self, username: str) -> int:
        """
        Создание нового пользователя
        
        Args:
            username: Имя пользователя
            
        Returns:
            ID созданного пользователя
        """
        # Валидация username
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValueError("Некорректный формат имени пользователя")
        
        try:
            result = self.db.execute_function('create_user', (username,))
            if result and len(result) > 0:
                return result[0]['create_user']
            raise Exception("Ошибка создания пользователя")
        except Exception as e:
            logger.error(f"Ошибка создания пользователя {username}: {e}")
            raise
    
    def create_user_with_telegram_id(self, username: str, telegram_id: int) -> int:
        """
        Создание нового пользователя с Telegram ID
        
        Args:
            username: Имя пользователя
            telegram_id: Telegram ID пользователя
            
        Returns:
            ID созданного пользователя
        """
        # Валидация username
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValueError("Некорректный формат имени пользователя")
        
        try:
            result = self.db.execute_function('create_user_with_telegram_id', (username, telegram_id))
            if result and len(result) > 0:
                return result[0]['create_user_with_telegram_id']
            raise Exception("Ошибка создания пользователя")
        except Exception as e:
            logger.error(f"Ошибка создания пользователя {username} с Telegram ID {telegram_id}: {e}")
            raise
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """
        Получение пользователя по ID
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Данные пользователя или None
        """
        try:
            result = self.db.execute_function('get_user_by_id', (user_id,))
            if result and len(result) > 0:
                return dict(result[0])
            return None
        except Exception as e:
            logger.error(f"Ошибка получения пользователя {user_id}: {e}")
            raise
    
    def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict]:
        """
        Получение пользователя по Telegram ID
        
        Args:
            telegram_id: Telegram ID пользователя
            
        Returns:
            Словарь с данными пользователя или None
        """
        try:
            result = self.db.execute_function('get_user_by_telegram_id', (telegram_id,))
            if result and len(result) > 0:
                return dict(result[0])
            return None
        except Exception as e:
            logger.error(f"Ошибка получения пользователя с Telegram ID {telegram_id}: {e}")
            raise
    
    def get_active_users(self) -> List[Dict]:
        """
        Получение списка активных пользователей
        
        Returns:
            Список активных пользователей
        """
        try:
            result = self.db.execute_function('get_active_users')
            return [dict(row) for row in result] if result else []
        except Exception as e:
            logger.error(f"Ошибка получения активных пользователей: {e}")
            raise
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """
        Получение пользователя по username
        
        Args:
            username: Имя пользователя
            
        Returns:
            Данные пользователя или None
        """
        try:
            result = self.db.execute_function('get_user_by_username', (username,))
            if result and len(result) > 0:
                return dict(result[0])
            return None
        except Exception as e:
            logger.error(f"Ошибка получения пользователя {username}: {e}")
            raise
    
    def update_trial_status(self, user_id: int, trial_used: bool) -> bool:
        """
        Обновление статуса пробного периода
        
        Args:
            user_id: ID пользователя
            trial_used: Использован ли пробный период
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_trial_status', (user_id, trial_used))
            return result[0]['update_trial_status'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса пробного периода для {user_id}: {e}")
            raise
    
    def update_trial_status_by_telegram_id(self, telegram_id: int, trial_used: bool) -> bool:
        """
        Обновление статуса пробного периода по Telegram ID
        
        Args:
            telegram_id: Telegram ID пользователя
            trial_used: Использован ли пробный период
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_trial_status_by_telegram_id', (telegram_id, trial_used))
            return result[0]['update_trial_status_by_telegram_id'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса пробного периода для Telegram ID {telegram_id}: {e}")
            raise
    
    def update_payment_status(self, user_id: int, is_paid: bool, payment_amount: float = 0.0) -> bool:
        """
        Обновление статуса оплаты
        
        Args:
            user_id: ID пользователя
            is_paid: Оплачен ли аккаунт
            payment_amount: Сумма платежа
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_payment_status', (user_id, is_paid, payment_amount))
            return result[0]['update_payment_status'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса оплаты для {user_id}: {e}")
            raise
    
    def update_payment_status_by_telegram_id(self, telegram_id: int, is_paid: bool, payment_amount: float = 0.0) -> bool:
        """
        Обновление статуса оплаты по Telegram ID
        
        Args:
            telegram_id: Telegram ID пользователя
            is_paid: Оплачен ли аккаунт
            payment_amount: Сумма платежа
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_payment_status_by_telegram_id', (telegram_id, is_paid, payment_amount))
            return result[0]['update_payment_status_by_telegram_id'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса оплаты для Telegram ID {telegram_id}: {e}")
            raise
    
    def update_telegram_channels_count(self, user_id: int, channels_count: int) -> bool:
        """
        Обновление количества Telegram каналов
        
        Args:
            user_id: ID пользователя
            channels_count: Количество каналов
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_telegram_channels_count', (user_id, channels_count))
            return result[0]['update_telegram_channels_count'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления количества каналов для {user_id}: {e}")
            raise
    
    def update_vk_connection(self, user_id: int, vk_connected: bool) -> bool:
        """
        Обновление статуса подключения VK
        
        Args:
            user_id: ID пользователя
            vk_connected: Подключен ли VK
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_vk_connection', (user_id, vk_connected))
            return result[0]['update_vk_connection'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса VK для {user_id}: {e}")
            raise
    
    def update_instagram_connection(self, user_id: int, instagram_connected: bool) -> bool:
        """
        Обновление статуса подключения Instagram
        
        Args:
            user_id: ID пользователя
            instagram_connected: Подключен ли Instagram
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_instagram_connection', (user_id, instagram_connected))
            return result[0]['update_instagram_connection'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса Instagram для {user_id}: {e}")
            raise
    
    def update_safe_mode(self, user_id: int, safe_mode: bool) -> bool:
        """
        Обновление безопасного режима
        
        Args:
            user_id: ID пользователя
            safe_mode: Включен ли безопасный режим
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_safe_mode', (user_id, safe_mode))
            return result[0]['update_safe_mode'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления безопасного режима для {user_id}: {e}")
            raise
    
    def delete_user(self, user_id: int) -> bool:
        """
        Удаление пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            True если удаление успешно
        """
        try:
            result = self.db.execute_function('delete_user', (user_id,))
            return result[0]['delete_user'] if result else False
        except Exception as e:
            logger.error(f"Ошибка удаления пользователя {user_id}: {e}")
            raise
    
    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> bool:
        """
        Обновление данных пользователя
        
        Args:
            user_id: ID пользователя
            update_data: Словарь с данными для обновления
            
        Returns:
            True если обновление успешно
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Формируем SQL запрос
            set_clauses = []
            values = []
            
            for key, value in update_data.items():
                set_clauses.append(f"{key} = %s")
                values.append(value)
            
            if not set_clauses:
                return False
            
            sql = f"""
                UPDATE users 
                SET {', '.join(set_clauses)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """
            values.append(user_id)
            
            cursor.execute(sql, values)
            conn.commit()
            
            return cursor.rowcount > 0
            
        except Exception as e:
            logger.error(f"Ошибка обновления пользователя {user_id}: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()

class PaymentHistoryManager:
    """Менеджер для работы с историей платежей"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_payment(self, user_id: int, payment_id: str, amount: float, description: str = "") -> bool:
        """
        Создание записи о платеже
        
        Args:
            user_id: ID пользователя
            payment_id: ID платежа
            amount: Сумма платежа
            description: Описание платежа
            
        Returns:
            True если создание успешно
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            sql = """
                INSERT INTO payment_history (user_id, payment_id, amount, status, description)
                VALUES (%s, %s, %s, 'pending', %s)
            """
            cursor.execute(sql, (user_id, payment_id, amount, description))
            conn.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"Ошибка создания платежа {payment_id}: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
    
    def get_payment_by_id(self, payment_id: str) -> Optional[Dict]:
        """
        Получение платежа по ID
        
        Args:
            payment_id: ID платежа
            
        Returns:
            Словарь с данными платежа или None
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            sql = """
                SELECT * FROM payment_history 
                WHERE payment_id = %s
            """
            cursor.execute(sql, (payment_id,))
            result = cursor.fetchone()
            
            return dict(result) if result else None
            
        except Exception as e:
            logger.error(f"Ошибка получения платежа {payment_id}: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
    
    def update_payment_status(self, payment_id: str, status: str, paid_at: datetime = None) -> bool:
        """
        Обновление статуса платежа
        
        Args:
            payment_id: ID платежа
            status: Новый статус
            paid_at: Дата оплаты (если статус 'paid')
            
        Returns:
            True если обновление успешно
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if status == 'paid' and paid_at:
                sql = """
                    UPDATE payment_history 
                    SET status = %s, paid_at = %s
                    WHERE payment_id = %s
                """
                cursor.execute(sql, (status, paid_at, payment_id))
            else:
                sql = """
                    UPDATE payment_history 
                    SET status = %s
                    WHERE payment_id = %s
                """
                cursor.execute(sql, (status, payment_id))
            
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            logger.error(f"Ошибка обновления статуса платежа {payment_id}: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()

class KnowledgeBaseManager:
    """Менеджер для работы с базами знаний"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_knowledge_base(self, user_id: int, knowledge_text: str) -> int:
        """
        Создание базы знаний
        
        Args:
            user_id: ID пользователя
            knowledge_text: Текст базы знаний
            
        Returns:
            ID созданной базы знаний
        """
        try:
            result = self.db.execute_function('create_knowledge_base', (user_id, knowledge_text))
            if result and len(result) > 0:
                return result[0]['create_knowledge_base']
            raise Exception("Ошибка создания базы знаний")
        except Exception as e:
            logger.error(f"Ошибка создания базы знаний для {user_id}: {e}")
            raise
    
    def get_knowledge_base(self, user_id: int) -> Optional[Dict]:
        """
        Получение базы знаний пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Данные базы знаний или None
        """
        try:
            result = self.db.execute_function('get_knowledge_base', (user_id,))
            if result and len(result) > 0:
                return dict(result[0])
            return None
        except Exception as e:
            logger.error(f"Ошибка получения базы знаний для {user_id}: {e}")
            raise
    
    def update_knowledge_base(self, user_id: int, knowledge_text: str) -> bool:
        """
        Обновление базы знаний
        
        Args:
            user_id: ID пользователя
            knowledge_text: Новый текст базы знаний
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_knowledge_base', (user_id, knowledge_text))
            return result[0]['update_knowledge_base'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления базы знаний для {user_id}: {e}")
            raise
    
    def delete_knowledge_base(self, user_id: int) -> bool:
        """
        Удаление базы знаний
        
        Args:
            user_id: ID пользователя
            
        Returns:
            True если удаление успешно
        """
        try:
            result = self.db.execute_function('delete_knowledge_base', (user_id,))
            return result[0]['delete_knowledge_base'] if result else False
        except Exception as e:
            logger.error(f"Ошибка удаления базы знаний для {user_id}: {e}")
            raise

class TelegramChannelsManager:
    """Менеджер для работы с Telegram каналами"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_telegram_channels(self, user_id: int, channel_ids: List[int]) -> int:
        """
        Создание записи Telegram каналов
        
        Args:
            user_id: ID пользователя
            channel_ids: Список ID каналов
            
        Returns:
            ID созданной записи
        """
        try:
            result = self.db.execute_function('create_telegram_channels', (user_id, channel_ids))
            if result and len(result) > 0:
                return result[0]['create_telegram_channels']
            raise Exception("Ошибка создания записи каналов")
        except Exception as e:
            logger.error(f"Ошибка создания записи каналов для {user_id}: {e}")
            raise
    
    def get_telegram_channels(self, user_id: int) -> Optional[Dict]:
        """
        Получение Telegram каналов пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Данные каналов или None
        """
        try:
            result = self.db.execute_function('get_telegram_channels', (user_id,))
            if result and len(result) > 0:
                return dict(result[0])
            return None
        except Exception as e:
            logger.error(f"Ошибка получения каналов для {user_id}: {e}")
            raise
    
    def add_telegram_channel(self, user_id: int, channel_id: int) -> bool:
        """
        Добавление нового Telegram канала
        
        Args:
            user_id: ID пользователя
            channel_id: ID канала
            
        Returns:
            True если добавление успешно
        """
        try:
            result = self.db.execute_function('add_telegram_channel', (user_id, channel_id))
            return result[0]['add_telegram_channel'] if result else False
        except Exception as e:
            logger.error(f"Ошибка добавления канала {channel_id} для {user_id}: {e}")
            raise
    
    def remove_telegram_channel(self, user_id: int, channel_id: int) -> bool:
        """
        Удаление Telegram канала
        
        Args:
            user_id: ID пользователя
            channel_id: ID канала
            
        Returns:
            True если удаление успешно
        """
        try:
            result = self.db.execute_function('remove_telegram_channel', (user_id, channel_id))
            return result[0]['remove_telegram_channel'] if result else False
        except Exception as e:
            logger.error(f"Ошибка удаления канала {channel_id} для {user_id}: {e}")
            raise
    
    def clear_telegram_channels(self, user_id: int) -> bool:
        """
        Очистка всех Telegram каналов пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            True если очистка успешна
        """
        try:
            result = self.db.execute_function('clear_telegram_channels', (user_id,))
            return result[0]['clear_telegram_channels'] if result else False
        except Exception as e:
            logger.error(f"Ошибка очистки каналов для {user_id}: {e}")
            raise

class ScheduledPostsManager:
    """Менеджер для работы с запланированными постами"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_scheduled_post(self, user_id: int, scheduled_datetime: datetime, 
                            post_text: str, photo_path: str = None) -> int:
        """
        Создание запланированного поста
        
        Args:
            user_id: ID пользователя
            scheduled_datetime: Время отправки
            post_text: Текст поста
            photo_path: Путь к фото
            
        Returns:
            ID созданного поста
        """
        try:
            result = self.db.execute_function('create_scheduled_post', 
                                           (user_id, scheduled_datetime, post_text, photo_path))
            if result and len(result) > 0:
                return result[0]['create_scheduled_post']
            raise Exception("Ошибка создания запланированного поста")
        except Exception as e:
            logger.error(f"Ошибка создания поста для {user_id}: {e}")
            raise
    
    def get_user_scheduled_posts(self, user_id: int) -> List[Dict]:
        """
        Получение всех запланированных постов пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список постов
        """
        try:
            result = self.db.execute_function('get_user_scheduled_posts', (user_id,))
            return [dict(row) for row in result] if result else []
        except Exception as e:
            logger.error(f"Ошибка получения постов для {user_id}: {e}")
            raise
    
    def get_posts_to_send(self, current_time: datetime = None) -> List[Dict]:
        """
        Получение постов для отправки
        
        Args:
            current_time: Текущее время (по умолчанию текущее)
            
        Returns:
            Список постов для отправки
        """
        try:
            if current_time is None:
                current_time = datetime.now()
            
            result = self.db.execute_function('get_posts_to_send', (current_time,))
            return [dict(row) for row in result] if result else []
        except Exception as e:
            logger.error(f"Ошибка получения постов для отправки: {e}")
            raise
    
    def get_scheduled_post(self, post_id: int) -> Optional[Dict]:
        """
        Получение поста по ID
        
        Args:
            post_id: ID поста
            
        Returns:
            Словарь с данными поста или None
        """
        try:
            result = self.db.execute_function('get_scheduled_post', (post_id,))
            return dict(result[0]) if result else None
        except Exception as e:
            logger.error(f"Ошибка получения поста: {e}")
            raise
    
    def update_post_status(self, post_id: int, status: str) -> bool:
        """
        Обновление статуса поста
        
        Args:
            post_id: ID поста
            status: Новый статус
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_post_status', (post_id, status))
            return result[0]['update_post_status'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления статуса поста {post_id}: {e}")
            raise
    
    def update_post_text(self, post_id: int, post_text: str) -> bool:
        """
        Обновление текста поста
        
        Args:
            post_id: ID поста
            post_text: Новый текст
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_post_text', (post_id, post_text))
            return result[0]['update_post_text'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления текста поста {post_id}: {e}")
            raise
    
    def update_post_photo(self, post_id: int, photo_path: str) -> bool:
        """
        Обновление пути к фото поста
        
        Args:
            post_id: ID поста
            photo_path: Новый путь к фото
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_post_photo', (post_id, photo_path))
            return result[0]['update_post_photo'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления фото поста {post_id}: {e}")
            raise
    
    def update_post_schedule(self, post_id: int, scheduled_datetime: datetime) -> bool:
        """
        Обновление времени отправки поста
        
        Args:
            post_id: ID поста
            scheduled_datetime: Новое время отправки
            
        Returns:
            True если обновление успешно
        """
        try:
            result = self.db.execute_function('update_post_schedule', (post_id, scheduled_datetime))
            return result[0]['update_post_schedule'] if result else False
        except Exception as e:
            logger.error(f"Ошибка обновления времени поста {post_id}: {e}")
            raise
    
    def delete_scheduled_post(self, post_id: int) -> bool:
        """
        Удаление запланированного поста
        
        Args:
            post_id: ID поста
            
        Returns:
            True если удаление успешно
        """
        try:
            result = self.db.execute_function('delete_scheduled_post', (post_id,))
            return result[0]['delete_scheduled_post'] if result else False
        except Exception as e:
            logger.error(f"Ошибка удаления поста {post_id}: {e}")
            raise
    
    def delete_user_posts(self, user_id: int) -> bool:
        """
        Удаление всех постов пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            True если удаление успешно
        """
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            sql = "DELETE FROM scheduled_posts WHERE user_id = %s"
            cursor.execute(sql, (user_id,))
            conn.commit()
            
            deleted_count = cursor.rowcount
            logger.info(f"Удалено {deleted_count} постов для пользователя {user_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Ошибка удаления постов пользователя {user_id}: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()

class AnalyticsManager:
    """Менеджер для аналитики и отчетов"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def get_user_statistics(self, user_id: int) -> Optional[Dict]:
        """
        Получение статистики пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Статистика пользователя или None
        """
        try:
            result = self.db.execute_function('get_user_statistics', (user_id,))
            if result and len(result) > 0:
                return dict(result[0])
            return None
        except Exception as e:
            logger.error(f"Ошибка получения статистики для {user_id}: {e}")
            raise
    
    def get_posts_by_status(self, status: str) -> List[Dict]:
        """
        Получение постов по статусу
        
        Args:
            status: Статус постов
            
        Returns:
            Список постов
        """
        try:
            result = self.db.execute_function('get_posts_by_status', (status,))
            return [dict(row) for row in result] if result else []
        except Exception as e:
            logger.error(f"Ошибка получения постов по статусу {status}: {e}")
            raise
    
    def get_expired_users(self, days_threshold: int = 30) -> List[Dict]:
        """
        Получение пользователей с истекшей подпиской
        
        Args:
            days_threshold: Порог дней для истечения подписки
            
        Returns:
            Список пользователей
        """
        try:
            result = self.db.execute_function('get_expired_users', (days_threshold,))
            return [dict(row) for row in result] if result else []
        except Exception as e:
            logger.error(f"Ошибка получения пользователей с истекшей подпиской: {e}")
            raise

class DatabaseFacade:
    """Фасад для работы с базой данных - основной интерфейс"""
    
    def __init__(self, connection_string: str):
        """
        Инициализация фасада БД
        
        Args:
            connection_string: Строка подключения к PostgreSQL
        """
        self.db_manager = DatabaseManager(connection_string)
        self.users = UserManager(self.db_manager)
        self.knowledge_bases = KnowledgeBaseManager(self.db_manager)
        self.telegram_channels = TelegramChannelsManager(self.db_manager)
        self.scheduled_posts = ScheduledPostsManager(self.db_manager)
        self.analytics = AnalyticsManager(self.db_manager)
        self.payment_history = PaymentHistoryManager(self.db_manager)
    
    def close(self):
        """Закрытие соединения с базой данных"""
        self.db_manager.close_connection()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

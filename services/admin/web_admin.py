# Веб-админка для управления базой данных
# Простой интерфейс с аутентификацией для редактирования всех таблиц

import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

# Добавляем корневую директорию в путь
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from core.database.database_manager import DatabaseFacade
from core.config.settings import get_database_url

logger = logging.getLogger(__name__)

class WebAdmin:
    """Веб-админка для управления базой данных"""
    
    ADMIN_PASSWORD = "vivat191205aismm3000"
    
    def __init__(self):
        """Инициализация админки"""
        self.db_url = get_database_url()
        self.db = DatabaseFacade(self.db_url)
        self.authenticated = False
        
        # Схема таблиц для отображения
        self.tables_schema = {
            'users': {
                'name': 'Пользователи',
                'fields': {
                    'id': {'type': 'integer', 'primary': True, 'editable': False},
                    'username': {'type': 'varchar', 'editable': True, 'required': True},
                    'telegram_id': {'type': 'bigint', 'editable': True},
                    'trial_used': {'type': 'boolean', 'editable': True},
                    'is_paid': {'type': 'boolean', 'editable': True},
                    'last_payment_date': {'type': 'timestamp', 'editable': True},
                    'total_paid': {'type': 'decimal', 'editable': True},
                    'telegram_channels_count': {'type': 'integer', 'editable': True},
                    'vk_connected': {'type': 'boolean', 'editable': True},
                    'instagram_connected': {'type': 'boolean', 'editable': True},
                    'safe_mode': {'type': 'boolean', 'editable': True},
                    'created_at': {'type': 'timestamp', 'editable': False},
                    'updated_at': {'type': 'timestamp', 'editable': False}
                }
            },
            'knowledge_bases': {
                'name': 'Базы знаний',
                'fields': {
                    'id': {'type': 'integer', 'primary': True, 'editable': False},
                    'user_id': {'type': 'integer', 'editable': True, 'required': True, 'foreign_key': 'users.id'},
                    'knowledge_text': {'type': 'text', 'editable': True, 'required': True},
                    'created_at': {'type': 'timestamp', 'editable': False},
                    'updated_at': {'type': 'timestamp', 'editable': False}
                }
            },
            'telegram_channels': {
                'name': 'Telegram каналы',
                'fields': {
                    'id': {'type': 'integer', 'primary': True, 'editable': False},
                    'user_id': {'type': 'integer', 'editable': True, 'required': True, 'foreign_key': 'users.id'},
                    'channel_ids': {'type': 'array', 'editable': True},
                    'created_at': {'type': 'timestamp', 'editable': False},
                    'updated_at': {'type': 'timestamp', 'editable': False}
                }
            },
            'scheduled_posts': {
                'name': 'Запланированные посты',
                'fields': {
                    'id': {'type': 'integer', 'primary': True, 'editable': False},
                    'user_id': {'type': 'integer', 'editable': True, 'required': True, 'foreign_key': 'users.id'},
                    'scheduled_datetime': {'type': 'timestamp', 'editable': True, 'required': True},
                    'post_text': {'type': 'text', 'editable': True, 'required': True},
                    'photo_path': {'type': 'varchar', 'editable': True},
                    'status': {'type': 'varchar', 'editable': True, 'choices': ['pending', 'sent', 'failed', 'cancelled']},
                    'created_at': {'type': 'timestamp', 'editable': False},
                    'updated_at': {'type': 'timestamp', 'editable': False}
                }
            }
        }
    
    def authenticate(self, password: str) -> bool:
        """Аутентификация администратора"""
        if password == self.ADMIN_PASSWORD:
            self.authenticated = True
            return True
        return False
    
    def logout(self):
        """Выход из системы"""
        self.authenticated = False
    
    def get_tables_list(self) -> List[Dict[str, str]]:
        """Получение списка таблиц"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        return [
            {'name': table_name, 'display_name': schema['name']}
            for table_name, schema in self.tables_schema.items()
        ]
    
    def get_table_data(self, table_name: str, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Получение данных таблицы"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        if table_name not in self.tables_schema:
            raise ValueError(f"Таблица {table_name} не найдена")
        
        try:
            # Получаем данные из таблицы
            query = f"SELECT * FROM {table_name} ORDER BY id LIMIT %s OFFSET %s"
            data = self.db.db_manager.execute_query(query, (limit, offset))
            
            # Получаем общее количество записей
            count_query = f"SELECT COUNT(*) as total FROM {table_name}"
            total_result = self.db.db_manager.execute_query(count_query)
            total = total_result[0]['total'] if total_result else 0
            
            return {
                'data': [dict(row) for row in data],
                'total': total,
                'limit': limit,
                'offset': offset,
                'schema': self.tables_schema[table_name]
            }
        except Exception as e:
            logger.error(f"Ошибка получения данных таблицы {table_name}: {e}")
            raise
    
    def get_record(self, table_name: str, record_id: int) -> Dict[str, Any]:
        """Получение конкретной записи"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        if table_name not in self.tables_schema:
            raise ValueError(f"Таблица {table_name} не найдена")
        
        try:
            query = f"SELECT * FROM {table_name} WHERE id = %s"
            result = self.db.db_manager.execute_query(query, (record_id,))
            
            if not result:
                raise ValueError(f"Запись с ID {record_id} не найдена")
            
            return dict(result[0])
        except Exception as e:
            logger.error(f"Ошибка получения записи {record_id} из таблицы {table_name}: {e}")
            raise
    
    def create_record(self, table_name: str, data: Dict[str, Any]) -> int:
        """Создание новой записи"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        if table_name not in self.tables_schema:
            raise ValueError(f"Таблица {table_name} не найдена")
        
        schema = self.tables_schema[table_name]
        
        # Фильтруем только редактируемые поля
        editable_fields = {}
        for k, v in data.items():
            if k in schema['fields'] and schema['fields'][k].get('editable', False):
                # Обработка специальных типов данных
                if schema['fields'][k]['type'] == 'array' and isinstance(v, str):
                    # Преобразуем строку в массив
                    editable_fields[k] = [x.strip() for x in v.split(',') if x.strip()]
                elif schema['fields'][k]['type'] == 'boolean':
                    # Обработка boolean
                    editable_fields[k] = v == 'true' if isinstance(v, str) else bool(v)
                else:
                    editable_fields[k] = v
        
        if not editable_fields:
            raise ValueError("Нет данных для создания записи")
        
        try:
            # Формируем SQL запрос
            fields = list(editable_fields.keys())
            values = list(editable_fields.values())
            placeholders = ['%s'] * len(fields)
            
            query = f"""
                INSERT INTO {table_name} ({', '.join(fields)})
                VALUES ({', '.join(placeholders)})
                RETURNING id
            """
            
            result = self.db.db_manager.execute_query(query, values)
            if result:
                return result[0]['id']
            else:
                raise Exception("Не удалось создать запись")
                
        except Exception as e:
            logger.error(f"Ошибка создания записи в таблице {table_name}: {e}")
            raise
    
    def update_record(self, table_name: str, record_id: int, data: Dict[str, Any]) -> bool:
        """Обновление записи"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        if table_name not in self.tables_schema:
            raise ValueError(f"Таблица {table_name} не найдена")
        
        schema = self.tables_schema[table_name]
        
        # Фильтруем только редактируемые поля
        editable_fields = {}
        for k, v in data.items():
            if k in schema['fields'] and schema['fields'][k].get('editable', False):
                # Обработка специальных типов данных
                if schema['fields'][k]['type'] == 'array' and isinstance(v, str):
                    # Преобразуем строку в массив
                    editable_fields[k] = [x.strip() for x in v.split(',') if x.strip()]
                elif schema['fields'][k]['type'] == 'boolean':
                    # Обработка boolean
                    editable_fields[k] = v == 'true' if isinstance(v, str) else bool(v)
                else:
                    editable_fields[k] = v
        
        if not editable_fields:
            raise ValueError("Нет данных для обновления")
        
        try:
            # Формируем SQL запрос
            set_clauses = []
            values = []
            
            for field, value in editable_fields.items():
                set_clauses.append(f"{field} = %s")
                values.append(value)
            
            values.append(record_id)
            
            query = f"""
                UPDATE {table_name} 
                SET {', '.join(set_clauses)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """
            
            result = self.db.db_manager.execute_query(query, values)
            return True
            
        except Exception as e:
            logger.error(f"Ошибка обновления записи {record_id} в таблице {table_name}: {e}")
            raise
    
    def delete_record(self, table_name: str, record_id: int) -> bool:
        """Удаление записи"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        if table_name not in self.tables_schema:
            raise ValueError(f"Таблица {table_name} не найдена")
        
        try:
            query = f"DELETE FROM {table_name} WHERE id = %s"
            self.db.db_manager.execute_query(query, (record_id,))
            return True
            
        except Exception as e:
            logger.error(f"Ошибка удаления записи {record_id} из таблицы {table_name}: {e}")
            raise
    
    def get_foreign_key_options(self, table_name: str, field_name: str) -> List[Dict[str, Any]]:
        """Получение опций для внешних ключей"""
        if not self.authenticated:
            raise PermissionError("Требуется аутентификация")
        
        schema = self.tables_schema.get(table_name, {})
        field_schema = schema.get('fields', {}).get(field_name, {})
        
        if 'foreign_key' not in field_schema:
            return []
        
        foreign_table = field_schema['foreign_key'].split('.')[0]
        
        try:
            query = f"SELECT id, username FROM {foreign_table} ORDER BY username"
            result = self.db.db_manager.execute_query(query)
            return [dict(row) for row in result]
        except Exception as e:
            logger.error(f"Ошибка получения опций для внешнего ключа {field_name}: {e}")
            return []
    
    def close(self):
        """Закрытие соединения с БД"""
        if hasattr(self, 'db'):
            self.db.close()

# База данных AI SMM Менеджера

## Обзор

База данных PostgreSQL для AI SMM Менеджера предоставляет полную инфраструктуру для хранения и управления данными пользователей, их баз знаний, подключенных социальных сетей и запланированных постов.

## Структура базы данных

### Основные таблицы

#### 1. `users` - Пользователи системы
- **id** - Уникальный идентификатор пользователя
- **username** - Имя пользователя (уникальное)
- **trial_used** - Использован ли пробный период
- **is_paid** - Оплачен ли аккаунт
- **last_payment_date** - Дата последнего платежа
- **total_paid** - Общая сумма платежей
- **telegram_channels_count** - Количество подключенных Telegram каналов
- **vk_connected** - Подключен ли VK
- **instagram_connected** - Подключен ли Instagram
- **safe_mode** - Включен ли безопасный режим
- **created_at** - Дата создания
- **updated_at** - Дата последнего обновления

#### 2. `knowledge_bases` - Базы знаний пользователей
- **id** - Уникальный идентификатор базы знаний
- **user_id** - Ссылка на пользователя
- **knowledge_text** - Текст базы знаний для AI
- **created_at** - Дата создания
- **updated_at** - Дата последнего обновления

#### 3. `telegram_channels` - Telegram каналы пользователей
- **id** - Уникальный идентификатор записи
- **user_id** - Ссылка на пользователя
- **channel_ids** - Массив ID Telegram каналов
- **created_at** - Дата создания
- **updated_at** - Дата последнего обновления

#### 4. `scheduled_posts` - Запланированные посты
- **id** - Уникальный идентификатор поста
- **user_id** - Ссылка на пользователя
- **scheduled_datetime** - Время запланированной отправки
- **post_text** - Текст поста
- **photo_path** - Путь к фотографии (опционально)
- **status** - Статус поста (pending/sent/failed/cancelled)
- **created_at** - Дата создания
- **updated_at** - Дата последнего обновления

### Индексы

Для оптимизации производительности созданы следующие индексы:
- `idx_users_username` - Поиск пользователей по username
- `idx_knowledge_bases_user_id` - Поиск баз знаний по пользователю
- `idx_telegram_channels_user_id` - Поиск каналов по пользователю
- `idx_scheduled_posts_user_datetime` - Поиск постов по пользователю и времени
- `idx_scheduled_posts_status` - Поиск постов по статусу

### Представления

#### 1. `user_full_info` - Полная информация о пользователе
Объединяет данные из всех таблиц для получения полной картины пользователя.

#### 2. `posts_ready_to_send` - Посты, готовые к отправке
Показывает посты со статусом 'pending', время отправки которых уже наступило.

## Функции PostgreSQL

### Управление пользователями
- `create_user(username)` - Создание нового пользователя
- `get_user_by_id(user_id)` - Получение пользователя по ID
- `get_user_by_username(username)` - Получение пользователя по username
- `update_trial_status(user_id, trial_used)` - Обновление статуса пробного периода
- `update_payment_status(user_id, is_paid, payment_amount)` - Обновление статуса оплаты
- `update_telegram_channels_count(user_id, channels_count)` - Обновление количества каналов
- `update_vk_connection(user_id, vk_connected)` - Обновление статуса VK
- `update_instagram_connection(user_id, instagram_connected)` - Обновление статуса Instagram
- `update_safe_mode(user_id, safe_mode)` - Обновление безопасного режима
- `delete_user(user_id)` - Удаление пользователя

### Управление базами знаний
- `create_knowledge_base(user_id, knowledge_text)` - Создание базы знаний
- `get_knowledge_base(user_id)` - Получение базы знаний пользователя
- `update_knowledge_base(user_id, knowledge_text)` - Обновление базы знаний
- `delete_knowledge_base(user_id)` - Удаление базы знаний

### Управление Telegram каналами
- `create_telegram_channels(user_id, channel_ids)` - Создание записи каналов
- `get_telegram_channels(user_id)` - Получение каналов пользователя
- `add_telegram_channel(user_id, channel_id)` - Добавление нового канала
- `remove_telegram_channel(user_id, channel_id)` - Удаление канала
- `clear_telegram_channels(user_id)` - Очистка всех каналов

### Управление запланированными постами
- `create_scheduled_post(user_id, scheduled_datetime, post_text, photo_path)` - Создание поста
- `get_user_scheduled_posts(user_id)` - Получение постов пользователя
- `get_posts_to_send(current_time)` - Получение постов для отправки
- `update_post_status(post_id, status)` - Обновление статуса поста
- `update_post_text(post_id, post_text)` - Обновление текста поста
- `update_post_photo(post_id, photo_path)` - Обновление фото поста
- `update_post_schedule(post_id, scheduled_datetime)` - Обновление времени отправки
- `delete_scheduled_post(post_id)` - Удаление поста

### Аналитика и отчеты
- `get_user_statistics(user_id)` - Статистика пользователя
- `get_posts_by_status(status)` - Посты по статусу
- `get_expired_users(days_threshold)` - Пользователи с истекшей подпиской

## Безопасность

### Защита от SQL инъекций
- Все функции используют параметризованные запросы
- Валидация входных данных на уровне функций
- Проверка формата username через регулярные выражения

### Права доступа
- Создан пользователь `aismm_app` с ограниченными правами
- Приложение работает только через функции, не имеет прямого доступа к таблицам
- Все функции созданы с `SECURITY DEFINER`

### Триггеры
- Автоматическое обновление поля `updated_at` при изменении записей
- Каскадное удаление связанных данных при удалении пользователя

## Установка и настройка

### Требования
- PostgreSQL 14+
- Python 3.8+
- psycopg2

### Шаги установки

1. **Создание базы данных**
```bash
python scripts/setup_database.py
```

2. **Проверка настройки**
```bash
python docs/database_usage_examples.py
```

### Переменные окружения
```bash
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=aismm_db
```

## Использование в Python

### Подключение к базе данных
```python
from core.database.database_manager import DatabaseFacade

# Создание подключения
db = DatabaseFacade("postgresql://aismm_app:password@localhost:5432/aismm_db")

# Работа с пользователями
user_id = db.users.create_user("john_doe")
user = db.users.get_user_by_id(user_id)

# Работа с базами знаний
kb_id = db.knowledge_bases.create_knowledge_base(user_id, "Текст базы знаний")

# Работа с каналами
db.telegram_channels.add_telegram_channel(user_id, 123456789)

# Работа с постами
post_id = db.scheduled_posts.create_scheduled_post(
    user_id, 
    datetime.now() + timedelta(hours=1), 
    "Текст поста"
)

# Закрытие соединения
db.close()
```

### Контекстный менеджер
```python
with DatabaseFacade(connection_string) as db:
    # Автоматическое закрытие соединения
    user = db.users.get_user_by_id(1)
```

## Производительность

### Оптимизация запросов
- Использование индексов для быстрого поиска
- Представления для сложных запросов
- Функции для инкапсуляции логики

### Мониторинг
- Логирование всех операций
- Обработка ошибок с детальной информацией
- Метрики производительности

## Резервное копирование

### Автоматические бэкапы
```bash
# Создание бэкапа
pg_dump -h localhost -U aismm_app -d aismm_db > backup.sql

# Восстановление
psql -h localhost -U aismm_app -d aismm_db < backup.sql
```

### Скрипт бэкапа
```bash
python scripts/backup.py
```

## Тестирование

### Запуск тестов
```bash
# Модульные тесты
python -m pytest tests/unit/

# Интеграционные тесты
python -m pytest tests/integration/

# Все тесты
python -m pytest tests/
```

### Примеры использования
```bash
# Запуск примеров
python docs/database_usage_examples.py
```

## Обслуживание

### Регулярные задачи
- Мониторинг производительности
- Анализ медленных запросов
- Очистка устаревших данных
- Обновление статистики

### Миграции
- Все изменения схемы выполняются через функции
- Версионирование схемы базы данных
- Откат изменений при необходимости

## Поддержка

### Логи
- Все операции логируются с уровнем INFO
- Ошибки логируются с уровнем ERROR
- Детальная информация об исключениях

### Мониторинг
- Проверка состояния соединений
- Мониторинг производительности функций
- Алерты при критических ошибках

## Заключение

База данных AI SMM Менеджера предоставляет надежную и безопасную основу для хранения всех данных системы. Архитектура с использованием функций PostgreSQL обеспечивает высокую производительность и безопасность, а Python интерфейс делает работу с данными простой и интуитивной.

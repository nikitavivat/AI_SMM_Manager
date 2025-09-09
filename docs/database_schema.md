# Схема базы данных AI SMM Менеджера

## Основные таблицы

### 1. users (Пользователи)
- `id` - Уникальный идентификатор
- `telegram_id` - ID пользователя в Telegram
- `username` - Имя пользователя
- `email` - Email (опционально)
- `subscription_status` - Статус подписки
- `subscription_expires` - Дата окончания подписки
- `created_at` - Дата регистрации
- `updated_at` - Дата обновления

### 2. social_accounts (Аккаунты соцсетей)
- `id` - Уникальный идентификатор
- `user_id` - Ссылка на пользователя
- `platform` - Платформа (telegram, instagram, vk)
- `account_name` - Имя аккаунта
- `access_token` - Токен доступа
- `refresh_token` - Токен обновления
- `is_active` - Активен ли аккаунт
- `created_at` - Дата подключения

### 3. knowledge_bases (Базы знаний)
- `id` - Уникальный идентификатор
- `user_id` - Ссылка на пользователя
- `name` - Название базы знаний
- `description` - Описание
- `content` - Содержимое (JSON)
- `created_at` - Дата создания
- `updated_at` - Дата обновления

### 4. posts (Посты)
- `id` - Уникальный идентификатор
- `user_id` - Ссылка на пользователя
- `account_id` - Ссылка на аккаунт соцсети
- `content` - Текст поста
- `media_files` - Медиа файлы (JSON)
- `hashtags` - Хештеги (JSON)
- `scheduled_time` - Время публикации
- `published_time` - Время фактической публикации
- `status` - Статус (draft, scheduled, published, failed)
- `metrics` - Метрики (JSON)
- `created_at` - Дата создания

### 5. payments (Платежи)
- `id` - Уникальный идентификатор
- `user_id` - Ссылка на пользователя
- `amount` - Сумма платежа
- `currency` - Валюта
- `payment_method` - Способ оплаты
- `status` - Статус платежа
- `yookassa_payment_id` - ID платежа в ЮKassa
- `created_at` - Дата создания
- `completed_at` - Дата завершения

### 6. subscriptions (Подписки)
- `id` - Уникальный идентификатор
- `user_id` - Ссылка на пользователя
- `plan_name` - Название тарифного плана
- `price` - Цена
- `duration_days` - Продолжительность в днях
- `features` - Доступные функции (JSON)
- `start_date` - Дата начала
- `end_date` - Дата окончания
- `is_active` - Активна ли подписка

### 7. admins (Администраторы)
- `id` - Уникальный идентификатор
- `username` - Имя пользователя
- `email` - Email
- `password_hash` - Хеш пароля
- `role` - Роль (super_admin, admin, moderator)
- `permissions` - Права доступа (JSON)
- `is_active` - Активен ли админ
- `created_at` - Дата создания

### 8. system_logs (Системные логи)
- `id` - Уникальный идентификатор
- `level` - Уровень лога (INFO, WARNING, ERROR)
- `message` - Сообщение
- `user_id` - Ссылка на пользователя (если применимо)
- `action` - Действие
- `ip_address` - IP адрес
- `created_at` - Дата создания

## Индексы и связи

### Основные индексы:
- `users.telegram_id` - Уникальный индекс
- `social_accounts.user_id_platform` - Составной индекс
- `posts.user_id_status` - Составной индекс
- `payments.user_id_status` - Составной индекс

### Внешние ключи:
- `social_accounts.user_id` → `users.id`
- `knowledge_bases.user_id` → `users.id`
- `posts.user_id` → `users.id`
- `posts.account_id` → `social_accounts.id`
- `payments.user_id` → `users.id`
- `subscriptions.user_id` → `users.id`

## Особенности схемы

1. **JSON поля** - для гибкого хранения настроек и метаданных
2. **Временные метки** - для отслеживания изменений
3. **Статусы** - для управления жизненным циклом объектов
4. **Мягкое удаление** - через флаг `is_active`
5. **Аудит** - через таблицу `system_logs`

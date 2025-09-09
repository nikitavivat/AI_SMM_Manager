# API эндпоинты AI SMM Менеджера

## Базовый URL
```
https://api.aismm.com/v1
```

## Аутентификация
Все запросы (кроме публичных) требуют заголовок:
```
Authorization: Bearer <access_token>
```

## 1. Аутентификация (/auth)

### POST /auth/register
Регистрация нового пользователя
```json
{
  "telegram_id": "123456789",
  "username": "user123",
  "email": "user@example.com"
}
```

### POST /auth/login
Вход через Telegram
```json
{
  "telegram_id": "123456789"
}
```

### POST /auth/refresh
Обновление токена доступа
```json
{
  "refresh_token": "refresh_token_here"
}
```

## 2. Пользователи (/users)

### GET /users/profile
Получение профиля пользователя

### PUT /users/profile
Обновление профиля
```json
{
  "username": "new_username",
  "email": "new_email@example.com"
}
```

### GET /users/subscription
Получение информации о подписке

### POST /users/subscription/upgrade
Обновление подписки
```json
{
  "plan_name": "premium",
  "payment_method": "card"
}
```

## 3. Социальные сети (/social)

### GET /social/accounts
Получение списка подключенных аккаунтов

### POST /social/accounts/connect
Подключение нового аккаунта
```json
{
  "platform": "instagram",
  "access_token": "token_here",
  "account_name": "my_account"
}
```

### DELETE /social/accounts/{account_id}
Отключение аккаунта

### POST /social/posts
Создание нового поста
```json
{
  "account_id": "123",
  "content": "Текст поста",
  "media_files": ["file1.jpg", "file2.mp4"],
  "hashtags": ["#smm", "#ai"],
  "scheduled_time": "2024-01-15T10:00:00Z"
}
```

### GET /social/posts
Получение списка постов

### PUT /social/posts/{post_id}
Редактирование поста

### DELETE /social/posts/{post_id}
Удаление поста

### GET /social/analytics
Получение аналитики по аккаунтам

## 4. База знаний (/knowledge)

### GET /knowledge/bases
Получение списка баз знаний

### POST /knowledge/bases
Создание новой базы знаний
```json
{
  "name": "Моя база знаний",
  "description": "Описание базы знаний",
  "content": "Содержимое базы знаний"
}
```

### PUT /knowledge/bases/{base_id}
Обновление базы знаний

### DELETE /knowledge/bases/{base_id}
Удаление базы знаний

### POST /knowledge/generate
Генерация контента через GPT
```json
{
  "base_id": "123",
  "prompt": "Создай пост о новых технологиях",
  "platform": "instagram"
}
```

## 5. Платежи (/payments)

### POST /payments/create
Создание платежа
```json
{
  "amount": 1000,
  "currency": "RUB",
  "plan_name": "premium"
}
```

### GET /payments/{payment_id}
Получение статуса платежа

### GET /payments/history
История платежей пользователя

### POST /payments/webhook
Webhook от ЮKassa для обновления статуса

## 6. Админка (/admin)

### GET /admin/users
Список всех пользователей (только для админов)

### PUT /admin/users/{user_id}
Редактирование пользователя (только для админов)

### DELETE /admin/users/{user_id}
Блокировка пользователя (только для админов)

### GET /admin/analytics
Общая аналитика системы (только для админов)

### GET /admin/logs
Системные логи (только для админов)

### POST /admin/notifications
Отправка уведомлений пользователям (только для админов)

## Коды ответов

- `200` - Успешный запрос
- `201` - Создан новый ресурс
- `400` - Ошибка в запросе
- `401` - Не авторизован
- `403` - Доступ запрещен
- `404` - Ресурс не найден
- `422` - Ошибка валидации
- `500` - Внутренняя ошибка сервера

## Пагинация
Для списков используется пагинация:
```
GET /api/endpoint?page=1&limit=20
```

## Фильтрация и сортировка
```
GET /api/endpoint?status=published&sort=created_at&order=desc
```

## Rate Limiting
- Обычные пользователи: 100 запросов в минуту
- Премиум пользователи: 500 запросов в минуту
- Админы: 1000 запросов в минуту

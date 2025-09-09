-- Добавление полей для подписки в таблицу users
-- Выполнить в базе данных aismm_db

-- Добавляем поля для отслеживания подписки
ALTER TABLE users ADD COLUMN IF NOT EXISTS trial_start_date TIMESTAMP;
ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_end_date TIMESTAMP;
ALTER TABLE users ADD COLUMN IF NOT EXISTS current_payment_id VARCHAR(255);
ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_status VARCHAR(20) DEFAULT 'trial';

-- Создаем индексы для быстрого поиска
CREATE INDEX IF NOT EXISTS idx_users_subscription_status ON users(subscription_status);
CREATE INDEX IF NOT EXISTS idx_users_subscription_end_date ON users(subscription_end_date);

-- Обновляем существующих пользователей
UPDATE users SET 
    subscription_status = CASE 
        WHEN is_paid = TRUE THEN 'active'
        WHEN trial_used = TRUE THEN 'expired'
        ELSE 'trial'
    END,
    trial_start_date = CASE 
        WHEN trial_used = TRUE THEN created_at
        ELSE NULL
    END,
    subscription_end_date = CASE 
        WHEN is_paid = TRUE AND last_payment_date IS NOT NULL THEN last_payment_date + INTERVAL '30 days'
        ELSE NULL
    END;

-- Создаем таблицу для истории платежей
CREATE TABLE IF NOT EXISTS payment_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    payment_id VARCHAR(255) NOT NULL UNIQUE,
    amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    paid_at TIMESTAMP,
    description TEXT
);

-- Создаем индекс для быстрого поиска по payment_id
CREATE INDEX IF NOT EXISTS idx_payment_history_payment_id ON payment_history(payment_id);
CREATE INDEX IF NOT EXISTS idx_payment_history_user_id ON payment_history(user_id);

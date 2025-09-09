-- =====================================================
-- Схема базы данных AI SMM Менеджера
-- PostgreSQL 14+
-- =====================================================

-- Создание базы данных (выполнить от имени postgres)
-- CREATE DATABASE aismm_db OWNER aismm_user;

-- Подключение к базе данных
-- \c aismm_db;

-- =====================================================
-- Создание таблиц
-- =====================================================

-- Таблица пользователей
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    trial_used BOOLEAN DEFAULT FALSE,
    is_paid BOOLEAN DEFAULT FALSE,
    last_payment_date TIMESTAMP,
    total_paid DECIMAL(10,2) DEFAULT 0.00,
    telegram_channels_count INTEGER DEFAULT 0,
    vk_connected BOOLEAN DEFAULT FALSE,
    instagram_connected BOOLEAN DEFAULT FALSE,
    safe_mode BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица баз знаний
CREATE TABLE knowledge_bases (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    knowledge_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица подключенных Telegram каналов
CREATE TABLE telegram_channels (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    channel_ids BIGINT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица запланированных постов
CREATE TABLE scheduled_posts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scheduled_datetime TIMESTAMP NOT NULL,
    post_text TEXT NOT NULL,
    photo_path VARCHAR(500),
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'sent', 'failed', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- Создание индексов для оптимизации
-- =====================================================

-- Индекс для поиска пользователей по username
CREATE INDEX idx_users_username ON users(username);

-- Индекс для поиска баз знаний по пользователю
CREATE INDEX idx_knowledge_bases_user_id ON knowledge_bases(user_id);

-- Индекс для поиска Telegram каналов по пользователю
CREATE INDEX idx_telegram_channels_user_id ON telegram_channels(user_id);

-- Индекс для поиска запланированных постов по пользователю и дате
CREATE INDEX idx_scheduled_posts_user_datetime ON scheduled_posts(user_id, scheduled_datetime);

-- Индекс для поиска постов по статусу
CREATE INDEX idx_scheduled_posts_status ON scheduled_posts(status);

-- =====================================================
-- Создание триггеров для автоматического обновления updated_at
-- =====================================================

-- Функция для обновления updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Триггеры для таблиц
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_knowledge_bases_updated_at BEFORE UPDATE ON knowledge_bases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_telegram_channels_updated_at BEFORE UPDATE ON telegram_channels
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_scheduled_posts_updated_at BEFORE UPDATE ON scheduled_posts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- Функции для работы с пользователями
-- =====================================================

-- Создание нового пользователя
CREATE OR REPLACE FUNCTION create_user(
    p_username VARCHAR(100)
)
RETURNS INTEGER AS $$
DECLARE
    new_user_id INTEGER;
BEGIN
    -- Проверка на SQL инъекции через валидацию username
    IF p_username !~ '^[a-zA-Z0-9_]+$' THEN
        RAISE EXCEPTION 'Invalid username format';
    END IF;
    
    -- Проверка на существование пользователя
    IF EXISTS (SELECT 1 FROM users WHERE username = p_username) THEN
        RAISE EXCEPTION 'User already exists';
    END IF;
    
    -- Создание пользователя
    INSERT INTO users (username) VALUES (p_username)
    RETURNING id INTO new_user_id;
    
    RETURN new_user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение пользователя по ID
CREATE OR REPLACE FUNCTION get_user_by_id(p_user_id INTEGER)
RETURNS TABLE(
    id INTEGER,
    username VARCHAR(100),
    trial_used BOOLEAN,
    is_paid BOOLEAN,
    last_payment_date TIMESTAMP,
    total_paid DECIMAL(10,2),
    telegram_channels_count INTEGER,
    vk_connected BOOLEAN,
    instagram_connected BOOLEAN,
    safe_mode BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT u.id, u.username, u.trial_used, u.is_paid, u.last_payment_date,
           u.total_paid, u.telegram_channels_count, u.vk_connected,
           u.instagram_connected, u.safe_mode, u.created_at, u.updated_at
    FROM users u
    WHERE u.id = p_user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение пользователя по username
CREATE OR REPLACE FUNCTION get_user_by_username(p_username VARCHAR(100))
RETURNS TABLE(
    id INTEGER,
    username VARCHAR(100),
    trial_used BOOLEAN,
    is_paid BOOLEAN,
    last_payment_date TIMESTAMP,
    total_paid DECIMAL(10,2),
    telegram_channels_count INTEGER,
    vk_connected BOOLEAN,
    instagram_connected BOOLEAN,
    safe_mode BOOLEAN,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
) AS $$
BEGIN
    -- Проверка на SQL инъекции
    IF p_username !~ '^[a-zA-Z0-9_]+$' THEN
        RAISE EXCEPTION 'Invalid username format';
    END IF;
    
    RETURN QUERY
    SELECT u.id, u.username, u.trial_used, u.is_paid, u.last_payment_date,
           u.total_paid, u.telegram_channels_count, u.vk_connected,
           u.instagram_connected, u.safe_mode, u.created_at, u.updated_at
    FROM users u
    WHERE u.username = p_username;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление статуса пробного периода
CREATE OR REPLACE FUNCTION update_trial_status(
    p_user_id INTEGER,
    p_trial_used BOOLEAN
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE users 
    SET trial_used = p_trial_used
    WHERE id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление статуса оплаты
CREATE OR REPLACE FUNCTION update_payment_status(
    p_user_id INTEGER,
    p_is_paid BOOLEAN,
    p_payment_amount DECIMAL(10,2) DEFAULT 0
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE users 
    SET is_paid = p_is_paid,
        last_payment_date = CASE WHEN p_is_paid THEN CURRENT_TIMESTAMP ELSE last_payment_date END,
        total_paid = total_paid + p_payment_amount
    WHERE id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление количества Telegram каналов
CREATE OR REPLACE FUNCTION update_telegram_channels_count(
    p_user_id INTEGER,
    p_channels_count INTEGER
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE users 
    SET telegram_channels_count = p_channels_count
    WHERE id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление статуса подключения VK
CREATE OR REPLACE FUNCTION update_vk_connection(
    p_user_id INTEGER,
    p_vk_connected BOOLEAN
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE users 
    SET vk_connected = p_vk_connected
    WHERE id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление статуса подключения Instagram
CREATE OR REPLACE FUNCTION update_instagram_connection(
    p_user_id INTEGER,
    p_instagram_connected BOOLEAN
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE users 
    SET instagram_connected = p_instagram_connected
    WHERE id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление безопасного режима
CREATE OR REPLACE FUNCTION update_safe_mode(
    p_user_id INTEGER,
    p_safe_mode BOOLEAN
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE users 
    SET safe_mode = p_safe_mode
    WHERE id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Удаление пользователя
CREATE OR REPLACE FUNCTION delete_user(p_user_id INTEGER)
RETURNS BOOLEAN AS $$
BEGIN
    DELETE FROM users WHERE id = p_user_id;
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- =====================================================
-- Функции для работы с базами знаний
-- =====================================================

-- Создание базы знаний
CREATE OR REPLACE FUNCTION create_knowledge_base(
    p_user_id INTEGER,
    p_knowledge_text TEXT
)
RETURNS INTEGER AS $$
DECLARE
    new_kb_id INTEGER;
BEGIN
    -- Проверка существования пользователя
    IF NOT EXISTS (SELECT 1 FROM users WHERE id = p_user_id) THEN
        RAISE EXCEPTION 'User not found';
    END IF;
    
    -- Создание базы знаний
    INSERT INTO knowledge_bases (user_id, knowledge_text) 
    VALUES (p_user_id, p_knowledge_text)
    RETURNING id INTO new_kb_id;
    
    RETURN new_kb_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение базы знаний пользователя
CREATE OR REPLACE FUNCTION get_knowledge_base(p_user_id INTEGER)
RETURNS TABLE(
    id INTEGER,
    knowledge_text TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT kb.id, kb.knowledge_text, kb.created_at, kb.updated_at
    FROM knowledge_bases kb
    WHERE kb.user_id = p_user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление базы знаний
CREATE OR REPLACE FUNCTION update_knowledge_base(
    p_user_id INTEGER,
    p_knowledge_text TEXT
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE knowledge_bases 
    SET knowledge_text = p_knowledge_text
    WHERE user_id = p_user_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Удаление базы знаний
CREATE OR REPLACE FUNCTION delete_knowledge_base(p_user_id INTEGER)
RETURNS BOOLEAN AS $$
BEGIN
    DELETE FROM knowledge_bases WHERE user_id = p_user_id;
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- =====================================================
-- Функции для работы с Telegram каналами
-- =====================================================

-- Создание записи Telegram каналов
CREATE OR REPLACE FUNCTION create_telegram_channels(
    p_user_id INTEGER,
    p_channel_ids BIGINT[]
)
RETURNS INTEGER AS $$
DECLARE
    new_tc_id INTEGER;
BEGIN
    -- Проверка существования пользователя
    IF NOT EXISTS (SELECT 1 FROM users WHERE id = p_user_id) THEN
        RAISE EXCEPTION 'User not found';
    END IF;
    
    -- Создание записи
    INSERT INTO telegram_channels (user_id, channel_ids) 
    VALUES (p_user_id, p_channel_ids)
    RETURNING id INTO new_tc_id;
    
    -- Обновление счетчика в таблице пользователей
    PERFORM update_telegram_channels_count(p_user_id, array_length(p_channel_ids, 1));
    
    RETURN new_tc_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение Telegram каналов пользователя
CREATE OR REPLACE FUNCTION get_telegram_channels(p_user_id INTEGER)
RETURNS TABLE(
    id INTEGER,
    channel_ids INTEGER[],
    created_at TIMESTAMP,
    updated_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT tc.id, tc.channel_ids, tc.created_at, tc.updated_at
    FROM telegram_channels tc
    WHERE tc.user_id = p_user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Добавление нового канала
CREATE OR REPLACE FUNCTION add_telegram_channel(
    p_user_id INTEGER,
    p_channel_id BIGINT
)
RETURNS BOOLEAN AS $$
DECLARE
    current_channels BIGINT[];
BEGIN
    -- Получение текущих каналов
    SELECT channel_ids INTO current_channels
    FROM telegram_channels
    WHERE user_id = p_user_id;
    
    -- Если записи нет, создаем новую
    IF current_channels IS NULL THEN
        INSERT INTO telegram_channels (user_id, channel_ids) 
        VALUES (p_user_id, ARRAY[p_channel_id]);
    ELSE
        -- Добавляем новый канал, если его еще нет
        IF NOT (p_channel_id = ANY(current_channels)) THEN
            UPDATE telegram_channels 
            SET channel_ids = array_append(channel_ids, p_channel_id)
            WHERE user_id = p_user_id;
        END IF;
    END IF;
    
    -- Обновление счетчика
    PERFORM update_telegram_channels_count(p_user_id, array_length(
        (SELECT channel_ids FROM telegram_channels WHERE user_id = p_user_id), 1
    ));
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Удаление канала
CREATE OR REPLACE FUNCTION remove_telegram_channel(
    p_user_id INTEGER,
    p_channel_id BIGINT
)
RETURNS BOOLEAN AS $$
DECLARE
    current_channels BIGINT[];
    new_channels BIGINT[];
BEGIN
    -- Получение текущих каналов
    SELECT channel_ids INTO current_channels
    FROM telegram_channels
    WHERE user_id = p_user_id;
    
    -- Удаление канала из массива
    new_channels := array_remove(current_channels, p_channel_id);
    
    -- Обновление записи
    UPDATE telegram_channels 
    SET channel_ids = new_channels
    WHERE user_id = p_user_id;
    
    -- Обновление счетчика
    PERFORM update_telegram_channels_count(p_user_id, array_length(new_channels, 1));
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Удаление всех каналов пользователя
CREATE OR REPLACE FUNCTION clear_telegram_channels(p_user_id INTEGER)
RETURNS BOOLEAN AS $$
BEGIN
    DELETE FROM telegram_channels WHERE user_id = p_user_id;
    
    -- Обновление счетчика
    PERFORM update_telegram_channels_count(p_user_id, 0);
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- =====================================================
-- Функции для работы с запланированными постами
-- =====================================================

-- Создание запланированного поста
CREATE OR REPLACE FUNCTION create_scheduled_post(
    p_user_id INTEGER,
    p_scheduled_datetime TIMESTAMP,
    p_post_text TEXT,
    p_photo_path VARCHAR(500) DEFAULT NULL
)
RETURNS INTEGER AS $$
DECLARE
    new_post_id INTEGER;
BEGIN
    -- Проверка существования пользователя
    IF NOT EXISTS (SELECT 1 FROM users WHERE id = p_user_id) THEN
        RAISE EXCEPTION 'User not found';
    END IF;
    
    -- Проверка корректности даты
    IF p_scheduled_datetime <= CURRENT_TIMESTAMP THEN
        RAISE EXCEPTION 'Scheduled datetime must be in the future';
    END IF;
    
    -- Создание поста
    INSERT INTO scheduled_posts (user_id, scheduled_datetime, post_text, photo_path) 
    VALUES (p_user_id, p_scheduled_datetime, p_post_text, p_photo_path)
    RETURNING id INTO new_post_id;
    
    RETURN new_post_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение всех запланированных постов пользователя
CREATE OR REPLACE FUNCTION get_user_scheduled_posts(p_user_id INTEGER)
RETURNS TABLE(
    id INTEGER,
    scheduled_datetime TIMESTAMP,
    post_text TEXT,
    photo_path VARCHAR(500),
    status VARCHAR(20),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT sp.id, sp.scheduled_datetime, sp.post_text, sp.photo_path,
           sp.status, sp.created_at, sp.updated_at
    FROM scheduled_posts sp
    WHERE sp.user_id = p_user_id
    ORDER BY sp.scheduled_datetime;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение постов для отправки (по времени)
CREATE OR REPLACE FUNCTION get_posts_to_send(p_current_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
RETURNS TABLE(
    id INTEGER,
    user_id INTEGER,
    scheduled_datetime TIMESTAMP,
    post_text TEXT,
    photo_path VARCHAR(500),
    status VARCHAR(20)
) AS $$
BEGIN
    RETURN QUERY
    SELECT sp.id, sp.user_id, sp.scheduled_datetime, sp.post_text, sp.photo_path, sp.status
    FROM scheduled_posts sp
    WHERE sp.status IN ('pending', 'failed') 
    AND sp.scheduled_datetime <= p_current_time
    ORDER BY sp.scheduled_datetime;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление статуса поста
CREATE OR REPLACE FUNCTION update_post_status(
    p_post_id INTEGER,
    p_status VARCHAR(20)
)
RETURNS BOOLEAN AS $$
BEGIN
    -- Проверка корректности статуса
    IF p_status NOT IN ('pending', 'sent', 'failed', 'cancelled') THEN
        RAISE EXCEPTION 'Invalid status';
    END IF;
    
    UPDATE scheduled_posts 
    SET status = p_status
    WHERE id = p_post_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление текста поста
CREATE OR REPLACE FUNCTION update_post_text(
    p_post_id INTEGER,
    p_post_text TEXT
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE scheduled_posts 
    SET post_text = p_post_text
    WHERE id = p_post_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление пути к фото
CREATE OR REPLACE FUNCTION update_post_photo(
    p_post_id INTEGER,
    p_photo_path VARCHAR(500)
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE scheduled_posts 
    SET photo_path = p_photo_path
    WHERE id = p_post_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Обновление времени отправки
CREATE OR REPLACE FUNCTION update_post_schedule(
    p_post_id INTEGER,
    p_scheduled_datetime TIMESTAMP
)
RETURNS BOOLEAN AS $$
BEGIN
    -- Проверка корректности даты
    IF p_scheduled_datetime <= CURRENT_TIMESTAMP THEN
        RAISE EXCEPTION 'Scheduled datetime must be in the future';
    END IF;
    
    UPDATE scheduled_posts 
    SET scheduled_datetime = p_scheduled_datetime
    WHERE id = p_post_id;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Удаление запланированного поста
CREATE OR REPLACE FUNCTION delete_scheduled_post(p_post_id INTEGER)
RETURNS BOOLEAN AS $$
BEGIN
    DELETE FROM scheduled_posts WHERE id = p_post_id;
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- =====================================================
-- Функции для аналитики и отчетов
-- =====================================================

-- Получение статистики пользователя
CREATE OR REPLACE FUNCTION get_user_statistics(p_user_id INTEGER)
RETURNS TABLE(
    total_posts INTEGER,
    sent_posts INTEGER,
    failed_posts INTEGER,
    pending_posts INTEGER,
    total_channels INTEGER,
    total_paid DECIMAL(10,2),
    days_since_last_payment INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(sp.id)::INTEGER as total_posts,
        COUNT(CASE WHEN sp.status = 'sent' THEN 1 END)::INTEGER as sent_posts,
        COUNT(CASE WHEN sp.status = 'failed' THEN 1 END)::INTEGER as failed_posts,
        COUNT(CASE WHEN sp.status = 'pending' THEN 1 END)::INTEGER as pending_posts,
        COALESCE(u.telegram_channels_count, 0) as total_channels,
        u.total_paid,
        EXTRACT(DAY FROM (CURRENT_TIMESTAMP - u.last_payment_date))::INTEGER as days_since_last_payment
    FROM users u
    LEFT JOIN scheduled_posts sp ON u.id = sp.user_id
    WHERE u.id = p_user_id
    GROUP BY u.id, u.telegram_channels_count, u.total_paid, u.last_payment_date;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение постов по статусу
CREATE OR REPLACE FUNCTION get_posts_by_status(p_status VARCHAR(20))
RETURNS TABLE(
    id INTEGER,
    user_id INTEGER,
    username VARCHAR(100),
    scheduled_datetime TIMESTAMP,
    post_text TEXT,
    photo_path VARCHAR(500),
    status VARCHAR(20)
) AS $$
BEGIN
    -- Проверка корректности статуса
    IF p_status NOT IN ('pending', 'sent', 'failed', 'cancelled') THEN
        RAISE EXCEPTION 'Invalid status';
    END IF;
    
    RETURN QUERY
    SELECT sp.id, sp.user_id, u.username, sp.scheduled_datetime, 
           sp.post_text, sp.photo_path, sp.status
    FROM scheduled_posts sp
    JOIN users u ON sp.user_id = u.id
    WHERE sp.status = p_status
    ORDER BY sp.scheduled_datetime;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Получение пользователей с истекшей подпиской
CREATE OR REPLACE FUNCTION get_expired_users(p_days_threshold INTEGER DEFAULT 30)
RETURNS TABLE(
    id INTEGER,
    username VARCHAR(100),
    last_payment_date TIMESTAMP,
    days_since_payment INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT u.id, u.username, u.last_payment_date,
           EXTRACT(DAY FROM (CURRENT_TIMESTAMP - u.last_payment_date))::INTEGER as days_since_payment
    FROM users u
    WHERE u.is_paid = TRUE 
    AND u.last_payment_date < (CURRENT_TIMESTAMP - INTERVAL '1 day' * p_days_threshold)
    ORDER BY u.last_payment_date;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- =====================================================
-- Создание пользователей и права доступа
-- =====================================================

-- Создание пользователя для приложения (выполнить от имени postgres)
-- CREATE USER aismm_app WITH PASSWORD 'secure_password';

-- Предоставление прав на выполнение функций
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO aismm_app;

-- Предоставление прав на таблицы
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO aismm_app;

-- Предоставление прав на последовательности
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO aismm_app;

-- =====================================================
-- Создание представлений для удобства
-- =====================================================

-- Представление для полной информации о пользователе
CREATE VIEW user_full_info AS
SELECT 
    u.id,
    u.username,
    u.trial_used,
    u.is_paid,
    u.last_payment_date,
    u.total_paid,
    u.telegram_channels_count,
    u.vk_connected,
    u.instagram_connected,
    u.safe_mode,
    u.created_at,
    u.updated_at,
    COALESCE(kb.knowledge_text, '') as knowledge_base,
    COALESCE(tc.channel_ids, '{}') as telegram_channels,
    COUNT(sp.id) as total_scheduled_posts,
    COUNT(CASE WHEN sp.status = 'pending' THEN 1 END) as pending_posts
FROM users u
LEFT JOIN knowledge_bases kb ON u.id = kb.user_id
LEFT JOIN telegram_channels tc ON u.id = tc.user_id
LEFT JOIN scheduled_posts sp ON u.id = sp.user_id
GROUP BY u.id, u.username, u.trial_used, u.is_paid, u.last_payment_date,
         u.total_paid, u.telegram_channels_count, u.vk_connected,
         u.instagram_connected, u.safe_mode, u.created_at, u.updated_at,
         kb.knowledge_text, tc.channel_ids;

-- Представление для постов, готовых к отправке
CREATE VIEW posts_ready_to_send AS
SELECT 
    sp.id,
    sp.user_id,
    u.username,
    sp.scheduled_datetime,
    sp.post_text,
    sp.photo_path,
    sp.status,
    sp.created_at
FROM scheduled_posts sp
JOIN users u ON sp.user_id = u.id
WHERE sp.status = 'pending' 
AND sp.scheduled_datetime <= CURRENT_TIMESTAMP
ORDER BY sp.scheduled_datetime;

-- =====================================================
-- Комментарии к таблицам и функциям
-- =====================================================

COMMENT ON TABLE users IS 'Основная таблица пользователей системы';
COMMENT ON TABLE knowledge_bases IS 'Базы знаний пользователей для AI генерации';
COMMENT ON TABLE telegram_channels IS 'Подключенные Telegram каналы пользователей';
COMMENT ON TABLE scheduled_posts IS 'Запланированные посты для публикации';

COMMENT ON FUNCTION create_user(VARCHAR) IS 'Создание нового пользователя';
COMMENT ON FUNCTION get_user_by_id(INTEGER) IS 'Получение пользователя по ID';
COMMENT ON FUNCTION update_payment_status(INTEGER, BOOLEAN, DECIMAL) IS 'Обновление статуса оплаты';
COMMENT ON FUNCTION create_knowledge_base(INTEGER, TEXT) IS 'Создание базы знаний';
COMMENT ON FUNCTION add_telegram_channel(INTEGER, INTEGER) IS 'Добавление Telegram канала';
COMMENT ON FUNCTION create_scheduled_post(INTEGER, TIMESTAMP, TEXT, VARCHAR) IS 'Создание запланированного поста';

-- =====================================================
-- Примеры использования
-- =====================================================

/*
-- Создание пользователя
SELECT create_user('john_doe');

-- Создание базы знаний
SELECT create_knowledge_base(1, 'Моя компания занимается разработкой программного обеспечения...');

-- Добавление Telegram канала
SELECT add_telegram_channel(1, 123456789);

-- Создание запланированного поста
SELECT create_scheduled_post(1, '2024-01-15 10:00:00', 'Новый продукт уже в продаже!', '/photos/product.jpg');

-- Получение статистики пользователя
SELECT * FROM get_user_statistics(1);

-- Получение постов для отправки
SELECT * FROM get_posts_to_send();

-- Получение активных пользователей
SELECT * FROM get_active_users();
*/

-- Функция для получения активных пользователей (с оплаченной подпиской или активным пробным периодом)
CREATE OR REPLACE FUNCTION get_active_users()
RETURNS SETOF users AS $$
BEGIN
    RETURN QUERY 
    SELECT * FROM users 
    WHERE is_paid = true 
       OR (trial_used = false AND created_at > CURRENT_DATE - INTERVAL '7 days');
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

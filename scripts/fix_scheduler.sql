-- Исправление функции get_posts_to_send для обработки постов со статусом 'failed'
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

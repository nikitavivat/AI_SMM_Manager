# Руководство по мониторингу AI SMM Менеджера

## Обзор системы мониторинга

### Цели мониторинга
- **Проактивное выявление проблем** - обнаружение проблем до их влияния на пользователей
- **Обеспечение производительности** - контроль времени отклика и пропускной способности
- **Бизнес-аналитика** - отслеживание ключевых метрик и трендов
- **Безопасность** - мониторинг подозрительной активности и атак

### Компоненты мониторинга
- **Системный мониторинг** - CPU, память, диск, сеть
- **Прикладной мониторинг** - API, база данных, внешние сервисы
- **Бизнес-мониторинг** - пользователи, посты, платежи
- **Логирование** - структурированные логи всех компонентов

## Системный мониторинг

### Мониторинг сервера
```bash
# Установка системных инструментов
sudo apt install -y htop iotop nethogs nmon

# Мониторинг в реальном времени
htop                    # Общий обзор системы
iotop                   # Мониторинг дисковых операций
nethogs                 # Мониторинг сетевого трафика
nmon                    # Комплексный мониторинг
```

### Ключевые метрики системы
- **CPU**: использование процессора, нагрузка, температура
- **Память**: использование RAM, swap, доступная память
- **Диск**: свободное место, IOPS, время отклика
- **Сеть**: пропускная способность, задержки, ошибки

### Алерты системы
```yaml
# prometheus/alerts.yml
groups:
  - name: system_alerts
    rules:
      - alert: HighCPUUsage
        expr: 100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Высокое использование CPU на {{ $labels.instance }}"
          description: "CPU используется на {{ $value }}% более 5 минут"
      
      - alert: HighMemoryUsage
        expr: (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100 > 85
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Высокое использование памяти на {{ $labels.instance }}"
          description: "Память используется на {{ $value }}% более 5 минут"
      
      - alert: DiskSpaceLow
        expr: (node_filesystem_avail_bytes / node_filesystem_size_bytes) * 100 < 15
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Заканчивается место на диске {{ $labels.mountpoint }}"
          description: "Осталось {{ $value }}% свободного места"
```

## Мониторинг базы данных

### PostgreSQL мониторинг
```sql
-- Создание пользователя для мониторинга
CREATE USER monitoring_user WITH PASSWORD 'monitoring_password';
GRANT pg_monitor TO monitoring_user;

-- Проверка активных соединений
SELECT count(*) as active_connections 
FROM pg_stat_activity 
WHERE state = 'active';

-- Проверка размера базы данных
SELECT 
    pg_size_pretty(pg_database_size(current_database())) as db_size,
    pg_size_pretty(pg_size_pretty(pg_total_relation_size('users'))) as users_table_size;

-- Проверка медленных запросов
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    rows
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;
```

### Redis мониторинг
```bash
# Подключение к Redis CLI
redis-cli

# Основные команды мониторинга
INFO                    # Общая информация
INFO memory             # Информация о памяти
INFO stats              # Статистика
INFO replication        # Информация о репликации
MONITOR                 # Мониторинг команд в реальном времени
```

### Метрики базы данных
- **PostgreSQL**: активные соединения, время выполнения запросов, размер БД
- **Redis**: использование памяти, количество команд, hit/miss ratio
- **Соединения**: пул соединений, время ожидания, ошибки подключения

## Прикладной мониторинг

### API мониторинг
```python
# middleware/monitoring.py
import time
from fastapi import Request
from prometheus_client import Counter, Histogram, Gauge

# Метрики для API
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')
ACTIVE_REQUESTS = Gauge('http_active_requests', 'Number of active HTTP requests')

async def monitoring_middleware(request: Request, call_next):
    start_time = time.time()
    ACTIVE_REQUESTS.inc()
    
    try:
        response = await call_next(request)
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        return response
    finally:
        duration = time.time() - start_time
        REQUEST_DURATION.observe(duration)
        ACTIVE_REQUESTS.dec()
```

### Telegram Bot мониторинг
```python
# services/telegram_bot/monitoring.py
from prometheus_client import Counter, Histogram, Gauge

# Метрики для бота
BOT_MESSAGES = Counter('telegram_messages_total', 'Total bot messages', ['command', 'status'])
BOT_RESPONSE_TIME = Histogram('telegram_response_time_seconds', 'Bot response time')
ACTIVE_USERS = Gauge('telegram_active_users', 'Number of active users')

class BotMonitoring:
    def track_message(self, command: str, status: str):
        BOT_MESSAGES.labels(command=command, status=status).inc()
    
    def track_response_time(self, duration: float):
        BOT_RESPONSE_TIME.observe(duration)
    
    def update_active_users(self, count: int):
        ACTIVE_USERS.set(count)
```

### Внешние API мониторинг
```python
# services/monitoring/external_apis.py
import time
import requests
from prometheus_client import Gauge, Counter

# Метрики для внешних API
API_RESPONSE_TIME = Gauge('external_api_response_time_seconds', 'External API response time', ['service'])
API_ERRORS = Counter('external_api_errors_total', 'External API errors', ['service', 'error_type'])

class ExternalAPIMonitoring:
    def monitor_openai_api(self):
        start_time = time.time()
        try:
            response = requests.get('https://api.openai.com/v1/models', timeout=10)
            duration = time.time() - start_time
            API_RESPONSE_TIME.labels(service='openai').set(duration)
            
            if response.status_code != 200:
                API_ERRORS.labels(service='openai', error_type='http_error').inc()
                
        except Exception as e:
            API_ERRORS.labels(service='openai', error_type='connection_error').inc()
    
    def monitor_yookassa_api(self):
        # Аналогичный мониторинг для ЮKassa
        pass
```

## Бизнес-мониторинг

### Метрики пользователей
```python
# services/monitoring/business_metrics.py
from prometheus_client import Gauge, Counter, Histogram
from datetime import datetime, timedelta

class BusinessMetrics:
    def __init__(self):
        self.total_users = Gauge('total_users', 'Total number of users')
        self.active_users = Gauge('active_users_24h', 'Active users in last 24 hours')
        self.new_users = Counter('new_users_total', 'Total new users')
        self.subscription_revenue = Counter('subscription_revenue_total', 'Total subscription revenue')
    
    def update_user_metrics(self):
        """Обновление метрик пользователей"""
        # Получение данных из БД
        total_count = self.get_total_users()
        active_count = self.get_active_users_24h()
        
        self.total_users.set(total_count)
        self.active_users.set(active_count)
    
    def track_new_user(self):
        """Отслеживание нового пользователя"""
        self.new_users.inc()
    
    def track_revenue(self, amount: float):
        """Отслеживание дохода"""
        self.subscription_revenue.inc(amount)
```

### Метрики контента
```python
class ContentMetrics:
    def __init__(self):
        self.total_posts = Gauge('total_posts', 'Total number of posts')
        self.posts_by_platform = Counter('posts_by_platform_total', 'Posts by platform', ['platform'])
        self.ai_generated_content = Counter('ai_generated_content_total', 'AI generated content')
        self.post_success_rate = Gauge('post_success_rate', 'Post success rate')
    
    def update_content_metrics(self):
        """Обновление метрик контента"""
        # Получение данных из БД
        total_posts = self.get_total_posts()
        success_rate = self.get_post_success_rate()
        
        self.total_posts.set(total_posts)
        self.post_success_rate.set(success_rate)
    
    def track_post_creation(self, platform: str, success: bool):
        """Отслеживание создания поста"""
        self.posts_by_platform.labels(platform=platform).inc()
        
        if success:
            # Обновление метрики успешности
            pass
```

## Логирование

### Структура логов
```python
# core/utils/logger.py
import logging
import json
from datetime import datetime
from pythonjsonlogger import jsonlogger

class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        
        # Добавление стандартных полей
        log_record['timestamp'] = datetime.utcnow().isoformat()
        log_record['level'] = record.levelname
        log_record['logger'] = record.name
        
        # Добавление контекста
        if hasattr(record, 'user_id'):
            log_record['user_id'] = record.user_id
        if hasattr(record, 'request_id'):
            log_record['request_id'] = record.request_id

def setup_logging():
    """Настройка системы логирования"""
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Форматтер для JSON логов
    formatter = CustomJsonFormatter(
        '%(timestamp)s %(level)s %(name)s %(message)s'
    )
    
    # Хендлер для файла
    file_handler = logging.FileHandler('logs/app.log')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Хендлер для консоли
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
```

### Логирование бизнес-событий
```python
# services/logging/business_logger.py
import logging
from typing import Dict, Any

class BusinessLogger:
    def __init__(self):
        self.logger = logging.getLogger('business')
    
    def log_user_registration(self, user_id: int, telegram_id: str, username: str):
        """Логирование регистрации пользователя"""
        self.logger.info('User registered', extra={
            'event_type': 'user_registration',
            'user_id': user_id,
            'telegram_id': telegram_id,
            'username': username,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def log_post_creation(self, post_id: int, user_id: int, platform: str, success: bool):
        """Логирование создания поста"""
        self.logger.info('Post created', extra={
            'event_type': 'post_creation',
            'post_id': post_id,
            'user_id': user_id,
            'platform': platform,
            'success': success,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def log_payment(self, payment_id: str, user_id: int, amount: float, status: str):
        """Логирование платежа"""
        self.logger.info('Payment processed', extra={
            'event_type': 'payment',
            'payment_id': payment_id,
            'user_id': user_id,
            'amount': amount,
            'status': status,
            'timestamp': datetime.utcnow().isoformat()
        })
```

## Prometheus и Grafana

### Конфигурация Prometheus
```yaml
# prometheus/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alerts.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093

scrape_configs:
  - job_name: 'aismm-api'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
    scrape_interval: 10s
  
  - job_name: 'aismm-telegram'
    static_configs:
      - targets: ['localhost:8002']
    metrics_path: '/metrics'
    scrape_interval: 10s
  
  - job_name: 'postgres'
    static_configs:
      - targets: ['localhost:9187']
    scrape_interval: 30s
  
  - job_name: 'redis'
    static_configs:
      - targets: ['localhost:9121']
    scrape_interval: 30s
  
  - job_name: 'node'
    static_configs:
      - targets: ['localhost:9100']
    scrape_interval: 30s
```

### Дашборды Grafana

#### Системный дашборд
- **CPU и память** - графики использования ресурсов
- **Диск** - свободное место, IOPS
- **Сеть** - трафик, задержки
- **Процессы** - количество процессов, нагрузка

#### API дашборд
- **Запросы** - количество запросов по эндпоинтам
- **Время отклика** - p50, p95, p99
- **Ошибки** - количество ошибок по типам
- **Активные соединения** - текущая нагрузка

#### Бизнес дашборд
- **Пользователи** - регистрации, активность
- **Контент** - количество постов, успешность
- **Платежи** - доходы, конверсия
- **AI использование** - количество генераций

## Алерты и уведомления

### Настройка Alertmanager
```yaml
# alertmanager/alertmanager.yml
global:
  smtp_smtp_host: 'smtp.gmail.com'
  smtp_smtp_port: 587
  smtp_smtp_user: 'alerts@aismm.com'
  smtp_smtp_pass: 'password'
  smtp_require_tls: true

route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'team-aismm'

receivers:
  - name: 'team-aismm'
    email_configs:
      - to: 'admin@aismm.com'
        send_resolved: true
    telegram_configs:
      - bot_token: 'your_bot_token'
        chat_id: 'your_chat_id'
        parse_mode: 'HTML'
        message: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'

inhibit_rules:
  - source_match:
      severity: 'critical'
    target_match:
      severity: 'warning'
    equal: ['alertname']
```

### Типы алертов
- **Критические** - полная недоступность сервиса
- **Предупреждения** - деградация производительности
- **Информационные** - важные события системы

### Каналы уведомлений
- **Email** - для администраторов
- **Telegram** - для быстрых уведомлений
- **SMS** - для критических алертов
- **Webhook** - для интеграции с внешними системами

## Мониторинг безопасности

### Аудит действий
```python
# services/security/audit_logger.py
import logging
from datetime import datetime
from typing import Dict, Any

class SecurityAuditLogger:
    def __init__(self):
        self.logger = logging.getLogger('security_audit')
    
    def log_login_attempt(self, user_id: int, ip_address: str, success: bool, reason: str = None):
        """Логирование попыток входа"""
        self.logger.warning('Login attempt', extra={
            'event_type': 'login_attempt',
            'user_id': user_id,
            'ip_address': ip_address,
            'success': success,
            'reason': reason,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def log_admin_action(self, admin_id: int, action: str, target: str, details: Dict[str, Any]):
        """Логирование действий администратора"""
        self.logger.info('Admin action', extra={
            'event_type': 'admin_action',
            'admin_id': admin_id,
            'action': action,
            'target': target,
            'details': details,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def log_suspicious_activity(self, user_id: int, activity_type: str, details: Dict[str, Any]):
        """Логирование подозрительной активности"""
        self.logger.warning('Suspicious activity detected', extra={
            'event_type': 'suspicious_activity',
            'user_id': user_id,
            'activity_type': activity_type,
            'details': details,
            'timestamp': datetime.utcnow().isoformat()
        })
```

### Мониторинг угроз
- **Множественные неудачные попытки входа**
- **Необычная активность пользователей**
- **Подозрительные IP адреса**
- **Аномальные паттерны использования API**

## Автоматизация мониторинга

### Скрипты автоматизации
```bash
#!/bin/bash
# scripts/health_check.sh

# Проверка основных сервисов
services=("aismm-telegram" "aismm-api" "aismm-admin" "postgresql" "redis-server")

for service in "${services[@]}"; do
    if ! systemctl is-active --quiet $service; then
        echo "Service $service is down!"
        # Отправка уведомления
        curl -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
             -d "chat_id=$CHAT_ID" \
             -d "text=Service $service is down!"
        
        # Попытка перезапуска
        systemctl restart $service
    fi
done

# Проверка места на диске
disk_usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $disk_usage -gt 85 ]; then
    echo "Disk usage is high: ${disk_usage}%"
    # Отправка уведомления
    curl -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
         -d "chat_id=$CHAT_ID" \
         -d "text=Disk usage is high: ${disk_usage}%"
fi
```

### Cron задачи
```bash
# Настройка автоматических проверок
sudo crontab -e

# Проверка каждые 5 минут
*/5 * * * * /opt/aiSMM/scripts/health_check.sh

# Ежедневный отчет в 9:00
0 9 * * * /opt/aiSMM/scripts/daily_report.sh

# Еженедельный отчет в воскресенье в 10:00
0 10 * * 0 /opt/aiSMM/scripts/weekly_report.sh
```

## Отчеты и аналитика

### Ежедневные отчеты
- Статус всех сервисов
- Количество пользователей
- Производительность системы
- Критические события

### Еженедельные отчеты
- Тренды использования
- Анализ производительности
- Планы по улучшению
- Бизнес-метрики

### Ежемесячные отчеты
- Полный анализ системы
- Прогнозы развития
- Рекомендации по оптимизации
- Финансовая отчетность

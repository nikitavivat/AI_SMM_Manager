# Руководство по развертыванию AI SMM Менеджера

## Требования к системе

### Минимальные требования
- **CPU**: 4 ядра
- **RAM**: 8 GB
- **Диск**: 100 GB SSD
- **ОС**: Ubuntu 20.04+ / CentOS 8+ / macOS 12+

### Рекомендуемые требования
- **CPU**: 8+ ядер
- **RAM**: 16+ GB
- **Диск**: 500 GB+ NVMe SSD
- **ОС**: Ubuntu 22.04 LTS

### Сетевое оборудование
- **Пропускная способность**: 100+ Mbps
- **Статический IP** для webhook'ов
- **SSL сертификат** (Let's Encrypt)
- **Firewall** с открытыми портами

## Подготовка сервера

### Обновление системы
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git vim htop
```

### Установка Python
```bash
sudo apt install -y python3.11 python3.11-venv python3.11-dev
sudo apt install -y python3-pip
```

### Установка PostgreSQL
```bash
sudo apt install -y postgresql postgresql-contrib
sudo systemctl enable postgresql
sudo systemctl start postgresql
```

### Установка Redis
```bash
sudo apt install -y redis-server
sudo systemctl enable redis-server
sudo systemctl start redis-server
```

### Установка Nginx
```bash
sudo apt install -y nginx
sudo systemctl enable nginx
sudo systemctl start nginx
```

## Настройка базы данных

### Создание пользователя и БД
```sql
sudo -u postgres psql
CREATE USER aismm_user WITH PASSWORD 'secure_password';
CREATE DATABASE aismm_db OWNER aismm_user;
GRANT ALL PRIVILEGES ON DATABASE aismm_db TO aismm_user;
\q
```

### Настройка PostgreSQL
```bash
sudo nano /etc/postgresql/*/main/postgresql.conf
# Изменить параметры:
# max_connections = 200
# shared_buffers = 256MB
# effective_cache_size = 1GB
# work_mem = 4MB
# maintenance_work_mem = 64MB
```

### Перезапуск PostgreSQL
```bash
sudo systemctl restart postgresql
```

## Настройка Redis

### Конфигурация Redis
```bash
sudo nano /etc/redis/redis.conf
# Изменить параметры:
# maxmemory 2gb
# maxmemory-policy allkeys-lru
# save 900 1
# save 300 10
# save 60 10000
```

### Перезапуск Redis
```bash
sudo systemctl restart redis-server
```

## Развертывание приложения

### Клонирование репозитория
```bash
cd /opt
sudo git clone https://github.com/your-username/aiSMM.git
sudo chown -R $USER:$USER aiSMM
cd aiSMM
```

### Создание виртуального окружения
```bash
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
```

### Установка зависимостей
```bash
pip install -r requirements.txt
```

### Настройка переменных окружения
```bash
cp env_example .env
nano .env
# Заполнить все необходимые значения
```

## Настройка Nginx

### Конфигурация для API
```nginx
server {
    listen 80;
    server_name api.aismm.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Конфигурация для админ панели
```nginx
server {
    listen 80;
    server_name admin.aismm.com;
    
    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Конфигурация для Telegram webhook
```nginx
server {
    listen 80;
    server_name webhook.aismm.com;
    
    location / {
        proxy_pass http://127.0.0.1:8002;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Перезапуск Nginx
```bash
sudo nginx -t
sudo systemctl restart nginx
```

## Настройка SSL сертификатов

### Установка Certbot
```bash
sudo apt install -y certbot python3-certbot-nginx
```

### Получение сертификатов
```bash
sudo certbot --nginx -d api.aismm.com
sudo certbot --nginx -d admin.aismm.com
sudo certbot --nginx -d webhook.aismm.com
```

### Автообновление сертификатов
```bash
sudo crontab -e
# Добавить строку:
# 0 12 * * * /usr/bin/certbot renew --quiet
```

## Настройка systemd сервисов

### Telegram Bot сервис
```bash
sudo nano /etc/systemd/system/aismm-telegram.service
```

```ini
[Unit]
Description=AI SMM Telegram Bot
After=network.target

[Service]
Type=simple
User=aismm
WorkingDirectory=/opt/aiSMM
Environment=PATH=/opt/aiSMM/venv/bin
ExecStart=/opt/aiSMM/venv/bin/python services/telegram_bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### API сервис
```bash
sudo nano /etc/systemd/system/aismm-api.service
```

```ini
[Unit]
Description=AI SMM API
After=network.target

[Service]
Type=simple
User=aismm
WorkingDirectory=/opt/aiSMM
Environment=PATH=/opt/aiSMM/venv/bin
ExecStart=/opt/aiSMM/venv/bin/python api/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Админ панель сервис
```bash
sudo nano /etc/systemd/system/aismm-admin.service
```

```ini
[Unit]
Description=AI SMM Admin Panel
After=network.target

[Service]
Type=simple
User=aismm
WorkingDirectory=/opt/aiSMM
Environment=PATH=/opt/aiSMM/venv/bin
ExecStart=/opt/aiSMM/venv/bin/python services/admin_service/admin_panel.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Активация сервисов
```bash
sudo systemctl daemon-reload
sudo systemctl enable aismm-telegram
sudo systemctl enable aismm-api
sudo systemctl enable aismm-admin
sudo systemctl start aismm-telegram
sudo systemctl start aismm-api
sudo systemctl start aismm-admin
```

## Настройка файрвола

### UFW настройка
```bash
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 5432
sudo ufw allow 6379
sudo ufw enable
```

### Проверка статуса
```bash
sudo ufw status
```

## Настройка мониторинга

### Установка Prometheus
```bash
cd /opt
wget https://github.com/prometheus/prometheus/releases/download/v2.45.0/prometheus-2.45.0.linux-amd64.tar.gz
tar xvf prometheus-*.tar.gz
cd prometheus-*
```

### Конфигурация Prometheus
```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'aismm-api'
    static_configs:
      - targets: ['localhost:8000']
  
  - job_name: 'aismm-telegram'
    static_configs:
      - targets: ['localhost:8002']
```

### Установка Grafana
```bash
sudo apt install -y grafana
sudo systemctl enable grafana-server
sudo systemctl start grafana-server
```

## Настройка резервного копирования

### Скрипт бэкапа
```bash
sudo nano /opt/backup_aismm.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Создание директории для бэкапов
mkdir -p $BACKUP_DIR

# Бэкап базы данных
pg_dump -h localhost -U aismm_user aismm_db > $BACKUP_DIR/db_backup_$DATE.sql

# Бэкап файлов приложения
tar -czf $BACKUP_DIR/app_backup_$DATE.tar.gz /opt/aiSMM

# Удаление старых бэкапов (старше 30 дней)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

### Настройка cron для автоматических бэкапов
```bash
sudo crontab -e
# Добавить строку:
# 0 2 * * * /opt/backup_aismm.sh >> /var/log/backup.log 2>&1
```

## Настройка логирования

### Ротация логов
```bash
sudo nano /etc/logrotate.d/aismm
```

```
/opt/aiSMM/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 aismm aismm
    postrotate
        systemctl reload aismm-telegram
        systemctl reload aismm-api
        systemctl reload aismm-admin
    endscript
}
```

## Тестирование развертывания

### Проверка сервисов
```bash
sudo systemctl status aismm-telegram
sudo systemctl status aismm-api
sudo systemctl status aismm-admin
```

### Проверка логов
```bash
sudo journalctl -u aismm-telegram -f
sudo journalctl -u aismm-api -f
sudo journalctl -u aismm-admin -f
```

### Проверка API
```bash
curl -X GET https://api.aismm.com/health
curl -X GET https://admin.aismm.com/health
```

### Проверка базы данных
```bash
psql -h localhost -U aismm_user -d aismm_db -c "SELECT version();"
```

## Обновление системы

### Процесс обновления
```bash
cd /opt/aiSMM
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart aismm-telegram
sudo systemctl restart aismm-api
sudo systemctl restart aismm-admin
```

### Откат изменений
```bash
cd /opt/aiSMM
git log --oneline
git checkout <commit_hash>
sudo systemctl restart aismm-telegram
sudo systemctl restart aismm-api
sudo systemctl restart aismm-admin
```

## Масштабирование

### Горизонтальное масштабирование
- Настройка балансировщика нагрузки
- Репликация базы данных
- Кластеризация Redis
- Микросервисная архитектура

### Вертикальное масштабирование
- Увеличение ресурсов сервера
- Оптимизация запросов к БД
- Кэширование на нескольких уровнях
- Асинхронная обработка задач

## Безопасность

### Регулярные обновления
```bash
sudo apt update && sudo apt upgrade -y
sudo apt autoremove -y
```

### Мониторинг безопасности
- Регулярные проверки логов
- Мониторинг подозрительной активности
- Обновление SSL сертификатов
- Резервное копирование

### Аудит системы
```bash
sudo apt install -y auditd
sudo systemctl enable auditd
sudo systemctl start auditd
```

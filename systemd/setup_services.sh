#!/bin/bash

# Скрипт настройки systemd сервисов для AI SMM

echo "🚀 Настройка systemd сервисов для AI SMM..."

# Создаем директории для логов
sudo mkdir -p /var/log/aismm
sudo chown administrator:administrator /var/log/aismm

# Копируем systemd файлы
sudo cp aismm-bot.service /etc/systemd/system/
sudo cp aismm-admin.service /etc/systemd/system/
sudo cp aismm-scheduler.service /etc/systemd/system/

# Перезагружаем systemd
sudo systemctl daemon-reload

# Включаем автозапуск сервисов
sudo systemctl enable aismm-bot.service
sudo systemctl enable aismm-admin.service
sudo systemctl enable aismm-scheduler.service

echo "✅ Сервисы настроены и включены для автозапуска"
echo ""
echo "📋 Доступные команды:"
echo "  sudo systemctl start aismm-bot      - Запустить бота"
echo "  sudo systemctl start aismm-admin    - Запустить админку"
echo "  sudo systemctl start aismm-scheduler - Запустить планировщик"
echo ""
echo "  sudo systemctl stop aismm-bot       - Остановить бота"
echo "  sudo systemctl stop aismm-admin     - Остановить админку"
echo "  sudo systemctl stop aismm-scheduler - Остановить планировщик"
echo ""
echo "  sudo systemctl status aismm-bot     - Статус бота"
echo "  sudo systemctl status aismm-admin   - Статус админки"
echo "  sudo systemctl status aismm-scheduler - Статус планировщика"
echo ""
echo "  sudo journalctl -u aismm-bot -f     - Логи бота"
echo "  sudo journalctl -u aismm-admin -f   - Логи админки"
echo "  sudo journalctl -u aismm-scheduler -f - Логи планировщика"

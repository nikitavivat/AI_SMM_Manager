# Основные настройки приложения SMM Менеджера
# Здесь будут храниться все константы и настройки приложения

import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# ЮКасса настройки
YOOKASSA_SHOP_ID = os.getenv("YOOKASSA_SHOP_ID")
YOOKASSA_SECRET_KEY = os.getenv("YOOKASSA_SECRET_KEY")

# Настройки подписки
SUBSCRIPTION_PRICE = 3000  # 3000 рублей
TRIAL_PERIOD_DAYS = 7  # 7 дней тестового периода
SUBSCRIPTION_PERIOD_DAYS = 30  # 30 дней подписки

# Настройки базы данных
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://smm_user:password@localhost:5432/smm_db")

def get_database_url():
    """Получение URL базы данных"""
    return DATABASE_URL

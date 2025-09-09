# rus: Создание оплаты связанные с оплатой через ЮКассу
# eng: Create payment using yookassa
import json
import uuid
from typing import Tuple, Optional

from yookassa import Configuration, Payment

from core.config.settings import YOOKASSA_SHOP_ID, YOOKASSA_SECRET_KEY, SUBSCRIPTION_PRICE

# Настройка ЮКассы
Configuration.configure(YOOKASSA_SHOP_ID, YOOKASSA_SECRET_KEY)


class YooKassaClient:
    """Клиент для работы с ЮКассой"""
    
    def __init__(self):
        self.shop_id = YOOKASSA_SHOP_ID
        self.secret_key = YOOKASSA_SECRET_KEY
    
    def create_payment(self, user_id: int, user_name: str, user_email: str = "") -> Tuple[str, str]:
        """
        Создание платежа для подписки
        
        Args:
            user_id: ID пользователя
            user_name: Имя пользователя
            user_email: Email пользователя (опционально)
            
        Returns:
            Tuple[str, str]: (payment_url, payment_id)
        """
        try:
            # Форматируем цену
            formatted_price = f"{SUBSCRIPTION_PRICE:.2f}"
            
            # Создаем платеж
            payment = Payment.create({
                "amount": {
                    "value": formatted_price,
                    "currency": "RUB"
                },
                "capture": True,
                "confirmation": {
                    "type": "redirect",
                    "return_url": "https://t.me/ai_smm_manager_bot"
                },
                "receipt": {
                    "customer": {
                        "full_name": user_name,
                        "email": user_email if user_email else f"user_{user_id}@example.com"
                    },
                    "items": [
                        {
                            "description": f"Подписка AI SMM Менеджер на 30 дней",
                            "quantity": "1.00",
                            "amount": {
                                "value": formatted_price,
                                "currency": "RUB"
                            },
                            "vat_code": "2",
                            "payment_subject": "commodity",
                            "payment_mode": "full_prepayment"
                        }
                    ]
                },
                "description": f"Подписка AI SMM Менеджер на 30 дней для пользователя {user_id}",
                "metadata": {
                    "user_id": str(user_id)
                }
            }, uuid.uuid4())
            
            # Получаем данные платежа
            data_str = payment.json()
            data = json.loads(data_str)
            
            # Извлекаем ссылку и ID платежа
            confirmation_url = data["confirmation"]["confirmation_url"]
            payment_id = data["id"]
            
            return confirmation_url, payment_id
            
        except Exception as e:
            raise Exception(f"Ошибка создания платежа: {e}")
    
    def check_payment_status(self, payment_id: str) -> bool:
        """
        Проверка статуса платежа
        
        Args:
            payment_id: ID платежа
            
        Returns:
            bool: True если платеж оплачен, False если нет
        """
        try:
            payment = Payment.find_one(payment_id)
            data = json.loads(payment.json())
            return data.get('status') == 'succeeded'
            
        except Exception as e:
            raise Exception(f"Ошибка проверки статуса платежа: {e}")
    
    def get_payment_info(self, payment_id: str) -> dict:
        """
        Получение информации о платеже
        
        Args:
            payment_id: ID платежа
            
        Returns:
            dict: Информация о платеже
        """
        try:
            payment = Payment.find_one(payment_id)
            data = json.loads(payment.json())
            return data
            
        except Exception as e:
            raise Exception(f"Ошибка получения информации о платеже: {e}")
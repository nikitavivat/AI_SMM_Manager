"""
Сервис управления подписками
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging

from core.database.database_manager import DatabaseManager
from core.config.settings import TRIAL_PERIOD_DAYS, SUBSCRIPTION_PERIOD_DAYS

logger = logging.getLogger(__name__)


class SubscriptionService:
    """Сервис для управления подписками пользователей"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def start_trial_period(self, user_id: int) -> bool:
        """
        Начать тестовый период для пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            bool: True если тестовый период успешно начат
        """
        try:
            # Проверяем, не использован ли уже тестовый период
            user = self.db.users.get_user_by_id(user_id)
            if not user:
                logger.error(f"Пользователь {user_id} не найден")
                return False
            
            if user.get('trial_used', False):
                logger.warning(f"Пользователь {user_id} уже использовал тестовый период")
                return False
            
            # Начинаем тестовый период
            trial_start = datetime.now()
            trial_end = trial_start + timedelta(days=TRIAL_PERIOD_DAYS)
            
            success = self.db.users.update_user(user_id, {
                'trial_used': True,
                'trial_start_date': trial_start,
                'subscription_status': 'trial',
                'subscription_end_date': trial_end
            })
            
            if success:
                logger.info(f"Тестовый период начат для пользователя {user_id} до {trial_end}")
                return True
            else:
                logger.error(f"Ошибка обновления пользователя {user_id}")
                return False
                
        except Exception as e:
            logger.error(f"Ошибка начала тестового периода для пользователя {user_id}: {e}")
            return False
    
    def activate_subscription(self, user_id: int, payment_id: str) -> bool:
        """
        Активировать подписку после успешной оплаты
        
        Args:
            user_id: ID пользователя
            payment_id: ID платежа
            
        Returns:
            bool: True если подписка успешно активирована
        """
        try:
            # Получаем информацию о платеже
            payment_info = self.db.payment_history.get_payment_by_id(payment_id)
            if not payment_info:
                logger.error(f"Платеж {payment_id} не найден")
                return False
            
            # Активируем подписку
            subscription_start = datetime.now()
            subscription_end = subscription_start + timedelta(days=SUBSCRIPTION_PERIOD_DAYS)
            
            success = self.db.users.update_user(user_id, {
                'is_paid': True,
                'subscription_status': 'active',
                'subscription_end_date': subscription_end,
                'last_payment_date': subscription_start,
                'current_payment_id': payment_id
            })
            
            if success:
                # Обновляем статус платежа
                self.db.payment_history.update_payment_status(payment_id, 'paid', subscription_start)
                logger.info(f"Подписка активирована для пользователя {user_id} до {subscription_end}")
                return True
            else:
                logger.error(f"Ошибка активации подписки для пользователя {user_id}")
                return False
                
        except Exception as e:
            logger.error(f"Ошибка активации подписки для пользователя {user_id}: {e}")
            return False
    
    def check_subscription_status(self, user_id: int) -> Dict[str, Any]:
        """
        Проверить статус подписки пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Dict с информацией о подписке
        """
        try:
            user = self.db.users.get_user_by_id(user_id)
            if not user:
                return {'status': 'not_found', 'has_access': False}
            
            status = user.get('subscription_status', 'trial')
            subscription_end = user.get('subscription_end_date')
            
            # Проверяем, не истекла ли подписка
            if subscription_end and datetime.now() > subscription_end:
                # Подписка истекла
                self.db.users.update_user(user_id, {'subscription_status': 'expired'})
                return {
                    'status': 'expired',
                    'has_access': False,
                    'expired_date': subscription_end,
                    'message': 'Подписка истекла. Необходимо продлить доступ.'
                }
            
            # Определяем доступ
            has_access = status in ['trial', 'active']
            
            return {
                'status': status,
                'has_access': has_access,
                'subscription_end': subscription_end,
                'trial_used': user.get('trial_used', False),
                'is_paid': user.get('is_paid', False)
            }
            
        except Exception as e:
            logger.error(f"Ошибка проверки статуса подписки для пользователя {user_id}: {e}")
            return {'status': 'error', 'has_access': False}
    
    def get_subscription_info(self, user_id: int) -> str:
        """
        Получить текстовую информацию о подписке для пользователя
        
        Args:
            user_id: ID пользователя
            
        Returns:
            str: Текстовая информация о подписке
        """
        try:
            status_info = self.check_subscription_status(user_id)
            status = status_info['status']
            subscription_end = status_info.get('subscription_end')
            
            if status == 'trial':
                if subscription_end:
                    days_left = (subscription_end - datetime.now()).days
                    return f"""
🆓 **Тестовый период**

⏰ Осталось дней: {days_left}
📅 Завершится: {subscription_end.strftime('%d.%m.%Y %H:%M')}

💡 После окончания тестового периода необходимо оформить подписку для продолжения работы.
"""
                else:
                    return """
🆓 **Тестовый период**

⏰ Тестовый период еще не начат
📅 Нажмите "Начать тестовый период" для активации
"""
            
            elif status == 'active':
                if subscription_end:
                    days_left = (subscription_end - datetime.now()).days
                    return f"""
✅ **Активная подписка**

⏰ Осталось дней: {days_left}
📅 Завершится: {subscription_end.strftime('%d.%m.%Y %H:%M')}
💰 Статус: Оплачено
"""
                else:
                    return """
✅ **Активная подписка**

💰 Статус: Оплачено
"""
            
            elif status == 'expired':
                return """
❌ **Подписка истекла**

⚠️ Доступ к функциям ограничен
💳 Необходимо продлить подписку для продолжения работы
"""
            
            else:
                return """
❓ **Статус не определен**

Обратитесь в поддержку для уточнения статуса подписки.
"""
                
        except Exception as e:
            logger.error(f"Ошибка получения информации о подписке для пользователя {user_id}: {e}")
            return "❌ Ошибка получения информации о подписке"
# Планировщик контент-планов
# Автоматическое создание недельных контент-планов каждый понедельник

import asyncio
import logging
import threading
import time
from datetime import datetime, timedelta
from typing import List
from services.content_planning.content_plan_service import ContentPlanService
from services.ai_service.gpt_client import GPTClient
from core.database.database_manager import DatabaseFacade

logger = logging.getLogger(__name__)

class ContentPlanScheduler:
    """Планировщик для автоматического создания контент-планов"""
    
    def __init__(self, db: DatabaseFacade, gpt_client: GPTClient):
        self.db = db
        self.gpt_client = gpt_client
        self.content_plan_service = ContentPlanService(gpt_client, db)
        self.scheduler_running = False
        self.scheduler_thread = None
    
    def start(self):
        """Запуск планировщика контент-планов в отдельном потоке"""
        if not self.scheduler_running:
            self.scheduler_running = True
            self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
            self.scheduler_thread.start()
            logger.info("Планировщик контент-планов запущен")
    
    def stop(self):
        """Остановка планировщика контент-планов"""
        self.scheduler_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Планировщик контент-планов остановлен")
    
    def _scheduler_loop(self):
        """Основной цикл планировщика контент-планов"""
        # Создаем новый event loop для планировщика
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            while self.scheduler_running:
                try:
                    # Проверяем, понедельник ли сегодня
                    if self._is_monday():
                        # Получаем всех активных пользователей
                        active_users = self._get_active_users()
                        
                        for user in active_users:
                            try:
                                # Проверяем, нужен ли новый контент-план
                                if self.content_plan_service.should_create_weekly_plan(user['id']):
                                    logger.info(f"Создание контент-плана для пользователя {user['id']}")
                                    
                                    # Создаем контент-план
                                    result = loop.run_until_complete(
                                        self.content_plan_service.generate_weekly_content_plan(user['id'])
                                    )
                                    
                                    if result['success']:
                                        logger.info(f"Контент-план создан для пользователя {user['id']}")
                                    else:
                                        logger.error(f"Ошибка создания контент-плана для пользователя {user['id']}: {result.get('error', 'Unknown error')}")
                                
                            except Exception as e:
                                logger.error(f"Ошибка обработки пользователя {user['id']}: {e}")
                    
                    # Ждем 1 час перед следующей проверкой
                    time.sleep(3600)
                    
                except Exception as e:
                    logger.error(f"Ошибка в планировщике контент-планов: {e}")
                    time.sleep(3600)  # Ждем час при ошибке
        finally:
            loop.close()
    
    def _is_monday(self) -> bool:
        """Проверка, понедельник ли сегодня"""
        return datetime.now().weekday() == 0
    
    def _get_active_users(self) -> List[dict]:
        """Получение списка активных пользователей"""
        try:
            # Получаем всех пользователей с оплаченной подпиской или активным пробным периодом
            users = self.db.users.get_active_users()
            return users
            
        except Exception as e:
            logger.error(f"Ошибка получения активных пользователей: {e}")
            return []
    
    async def create_plan_for_user(self, user_id: int) -> bool:
        """Создание контент-плана для конкретного пользователя"""
        try:
            result = await self.content_plan_service.generate_weekly_content_plan(user_id)
            return result['success']
        except Exception as e:
            logger.error(f"Ошибка создания контент-плана для пользователя {user_id}: {e}")
            return False

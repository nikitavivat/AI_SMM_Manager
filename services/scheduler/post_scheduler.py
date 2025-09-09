# Планировщик постов
# Автоматическая отправка запланированных постов в социальные сети

import asyncio
import logging
import threading
import time
import os
from datetime import datetime
from typing import List, Dict, Any
from aiogram import Bot
from aiogram.types import BufferedInputFile, FSInputFile
from core.database.database_manager import DatabaseFacade
from services.payment_service.subscription import SubscriptionService

logger = logging.getLogger(__name__)

class PostScheduler:
    """Планировщик для автоматической отправки постов"""
    
    def __init__(self, bot: Bot, db: DatabaseFacade, main_loop: asyncio.AbstractEventLoop = None):
        self.bot = bot
        self.db = db
        self.main_loop = main_loop
        self.scheduler_running = False
        self.scheduler_thread = None
        self.subscription_service = SubscriptionService(db)
    
    def start(self):
        """Запуск планировщика постов в отдельном потоке"""
        if not self.scheduler_running:
            self.scheduler_running = True
            self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
            self.scheduler_thread.start()
            logger.info("Планировщик постов запущен")
    
    def stop(self):
        """Остановка планировщика постов"""
        self.scheduler_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Планировщик постов остановлен")
    
    def _scheduler_loop(self):
        """Основной цикл планировщика постов"""
        try:
            while self.scheduler_running:
                try:
                    # Получаем посты для отправки
                    posts_to_send = self.db.scheduled_posts.get_posts_to_send()
                    
                    if posts_to_send:
                        logger.info(f"Найдено {len(posts_to_send)} постов для отправки")
                        for post in posts_to_send:
                            logger.info(f"Отправляем пост {post['id']} со статусом {post['status']}")
                            # Отправляем пост в основном event loop
                            if self.main_loop and not self.main_loop.is_closed():
                                future = asyncio.run_coroutine_threadsafe(
                                    self._send_scheduled_post(post), 
                                    self.main_loop
                                )
                                # Ждем завершения с таймаутом
                                try:
                                    future.result(timeout=30)
                                except Exception as e:
                                    logger.error(f"Ошибка выполнения задачи отправки поста {post['id']}: {e}")
                            else:
                                logger.error("Основной event loop недоступен")
                    
                    # Ждем 30 секунд перед следующей проверкой
                    time.sleep(30)
                    
                except Exception as e:
                    logger.error(f"Ошибка в планировщике постов: {e}")
                    time.sleep(60)  # Ждем минуту при ошибке
        except Exception as e:
            logger.error(f"Критическая ошибка в планировщике: {e}")
    
    async def _send_scheduled_post(self, post: Dict[str, Any]):
        """Отправка запланированного поста во все каналы пользователя"""
        try:
            user_id = post['user_id']
            
            # Проверяем статус подписки пользователя
            subscription_status = self.subscription_service.check_subscription_status(user_id)
            if not subscription_status['has_access']:
                logger.info(f"У пользователя {user_id} нет активной подписки - отменяем пост {post['id']}")
                # Обновляем статус поста на "отменен"
                self.db.scheduled_posts.update_post_status(post['id'], 'cancelled')
                return
            
            # Получаем информацию о пользователе для проверки безопасного режима
            user = self.db.users.get_user_by_id(user_id)
            if not user:
                logger.error(f"Пользователь {user_id} не найден")
                return
            
            # Проверяем безопасный режим
            if user.get('safe_mode', True):
                # Отправляем пост в чат для подтверждения
                await self._send_post_for_confirmation(post, user_id)
                return
            
            # Получаем каналы пользователя
            channels = self.db.telegram_channels.get_telegram_channels(user_id)
            
            if not channels or not channels.get('channel_ids'):
                logger.info(f"У пользователя {user_id} нет подключенных каналов - отменяем пост {post['id']}")
                # Обновляем статус поста на "отменен"
                self.db.scheduled_posts.update_post_status(post['id'], 'cancelled')
                return
            
            # Отправляем пост во все каналы
            sent_count = 0
            for channel_id in channels['channel_ids']:
                try:
                    # Если есть фото, отправляем фото с caption
                    photo_path = post.get('photo_path', '')
                    if photo_path:
                        # Проверяем существование файла (может быть относительный или абсолютный путь)
                        if not os.path.isabs(photo_path):
                            # Если путь относительный, делаем его абсолютным
                            photo_path = os.path.abspath(photo_path)
                        
                        if os.path.exists(photo_path):
                            # Проверяем длину текста для подписи к фото (максимум 1024 символа)
                            if len(post['post_text']) > 1024:
                                logger.info(f"Текст поста {post['id']} слишком длинный для подписи к фото, отправляем только текст")
                                await self.bot.send_message(
                                    chat_id=channel_id,
                                    text=post['post_text'],
                                    parse_mode="HTML"
                                )
                            else:
                                logger.info(f"Отправляем пост {post['id']} с фото: {photo_path}")
                                # Используем FSInputFile для избежания проблем с контекстным менеджером
                                photo_file = FSInputFile(photo_path, filename="post_photo.jpg")
                                await self.bot.send_photo(
                                    chat_id=channel_id,
                                    photo=photo_file,
                                    caption=post['post_text'],
                                    parse_mode="HTML"
                                )
                        else:
                            logger.warning(f"Файл фото не найден: {photo_path}")
                            # Отправляем только текст, если фото не найдено
                            await self.bot.send_message(
                                chat_id=channel_id,
                                text=post['post_text'],
                                parse_mode="HTML"
                            )
                    else:
                        # Если фото нет, отправляем только текст
                        logger.info(f"Отправляем пост {post['id']} без фото (путь не указан)")
                        await self.bot.send_message(
                            chat_id=channel_id,
                            text=post['post_text'],
                            parse_mode="HTML"
                        )
                    
                    sent_count += 1
                    logger.info(f"Пост {post['id']} отправлен в канал {channel_id}")
                    
                except Exception as e:
                    logger.error(f"Ошибка отправки поста {post['id']} в канал {channel_id}: {e}")
            
            # Обновляем статус поста
            if sent_count > 0:
                self.db.scheduled_posts.update_post_status(post['id'], 'sent')
                logger.info(f"Пост {post['id']} успешно отправлен в {sent_count} каналов")
            else:
                self.db.scheduled_posts.update_post_status(post['id'], 'failed')
                logger.error(f"Пост {post['id']} не удалось отправить ни в один канал")
                
        except Exception as e:
            logger.error(f"Ошибка отправки поста {post['id']}: {e}")
            # Обновляем статус на failed
            try:
                self.db.scheduled_posts.update_post_status(post['id'], 'failed')
            except:
                pass
    
    async def send_post_now(self, post_id: int, user_id: int) -> bool:
        """
        Немедленная отправка поста
        
        Args:
            post_id: ID поста
            user_id: ID пользователя
            
        Returns:
            True если отправка успешна
        """
        try:
            # Получаем пост из базы данных
            post = self.db.scheduled_posts.get_scheduled_post(post_id)
            if not post:
                logger.error(f"Пост {post_id} не найден")
                return False
            
            # Получаем каналы пользователя
            channels = self.db.telegram_channels.get_telegram_channels(user_id)
            
            if not channels or not channels.get('channel_ids'):
                logger.info(f"У пользователя {user_id} нет подключенных каналов для немедленной отправки")
                return False
            
            # Отправляем пост во все каналы
            sent_count = 0
            for channel_id in channels['channel_ids']:
                try:
                    # Если есть фото, отправляем фото с caption
                    photo_path = post.get('photo_path', '')
                    if photo_path:
                        # Проверяем существование файла (может быть относительный или абсолютный путь)
                        if not os.path.isabs(photo_path):
                            # Если путь относительный, делаем его абсолютным
                            photo_path = os.path.abspath(photo_path)
                        
                        if os.path.exists(photo_path):
                            # Проверяем длину текста для подписи к фото (максимум 1024 символа)
                            if len(post['post_text']) > 1024:
                                logger.info(f"Текст поста {post['id']} слишком длинный для подписи к фото, отправляем только текст (ручная отправка)")
                                await self.bot.send_message(
                                    chat_id=channel_id,
                                    text=post['post_text'],
                                    parse_mode="HTML"
                                )
                            else:
                                logger.info(f"Отправляем пост {post['id']} с фото (ручная отправка): {photo_path}")
                                # Используем FSInputFile для избежания проблем с контекстным менеджером
                                photo_file = FSInputFile(photo_path, filename="post_photo.jpg")
                                await self.bot.send_photo(
                                    chat_id=channel_id,
                                    photo=photo_file,
                                    caption=post['post_text'],
                                    parse_mode="HTML"
                                )
                        else:
                            logger.warning(f"Файл фото не найден (ручная отправка): {photo_path}")
                            # Отправляем только текст, если фото не найдено
                            await self.bot.send_message(
                                chat_id=channel_id,
                                text=post['post_text'],
                                parse_mode="HTML"
                            )
                    else:
                        # Если фото нет, отправляем только текст
                        logger.info(f"Отправляем пост {post['id']} без фото (ручная отправка) (путь не указан)")
                        await self.bot.send_message(
                            chat_id=channel_id,
                            text=post['post_text'],
                            parse_mode="HTML"
                        )
                    
                    sent_count += 1
                    logger.info(f"Пост {post['id']} отправлен в канал {channel_id} (ручная отправка)")
                    
                except Exception as e:
                    logger.error(f"Ошибка отправки поста {post['id']} в канал {channel_id}: {e}")
            
            # Обновляем статус поста
            if sent_count > 0:
                self.db.scheduled_posts.update_post_status(post['id'], 'sent')
                return True
            else:
                self.db.scheduled_posts.update_post_status(post['id'], 'failed')
                return False
                
        except Exception as e:
            logger.error(f"Ошибка немедленной отправки поста {post_id}: {e}")
            return False
    
    async def _send_post_for_confirmation(self, post: Dict[str, Any], user_id: int):
        """Отправка поста в чат для подтверждения (безопасный режим)"""
        try:
            # Получаем Telegram ID пользователя
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT telegram_id FROM users WHERE id = %s", (user_id,))
            result = cursor.fetchone()
            cursor.close()
            
            if not result:
                logger.error(f"Telegram ID для пользователя {user_id} не найден")
                return
            
            telegram_id = result[0]
            
            # Формируем сообщение для подтверждения
            confirmation_text = f"""
🛡️ **Безопасный режим**

Пост готов к отправке:

{post['post_text']}

Время отправки: {post['scheduled_datetime'].strftime('%d.%m.%Y %H:%M')}
"""
            
            # Создаем клавиатуру с кнопками подтверждения
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✅ Отправить", callback_data=f"confirm_post_{post['id']}")],
                [InlineKeyboardButton(text="❌ Отменить", callback_data=f"cancel_post_{post['id']}")]
            ])
            
            # Отправляем пост в чат
            photo_path = post.get('photo_path', '')
            if photo_path and os.path.exists(photo_path):
                # Отправляем фото с подписью
                with open(photo_path, 'rb') as photo_file:
                    await self.bot.send_photo(
                        chat_id=telegram_id,
                        photo=photo_file,
                        caption=confirmation_text,
                        parse_mode="HTML",
                        reply_markup=keyboard
                    )
            else:
                # Отправляем только текст
                await self.bot.send_message(
                    chat_id=telegram_id,
                    text=confirmation_text,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
            
            logger.info(f"Пост {post['id']} отправлен на подтверждение пользователю {telegram_id}")
            
        except Exception as e:
            logger.error(f"Ошибка отправки поста на подтверждение {post['id']}: {e}")

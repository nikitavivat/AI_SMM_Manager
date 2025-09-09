"""
Command handlers for Telegram bot
"""

import logging
from aiogram import types
from aiogram.fsm.context import FSMContext

from core.messages import (
    WELCOME_NEW_USER, WELCOME_TRIAL_EXPIRED, WELCOME_PAID_USER,
    ERROR_DATABASE_CONNECTION, ERROR_USER_NOT_FOUND, ERROR_GENERAL,
    KNOWLEDGE_BASE_EMPTY, KNOWLEDGE_BASE_EXISTS
)
from services.telegram_bot.keyboards import (
    create_main_menu, create_knowledge_base_keyboard, create_welcome_keyboard,
    create_profile_keyboard
)
from services.telegram_bot.utils import format_user_profile, format_knowledge_base_info

logger = logging.getLogger(__name__)


class CommandHandlers:
    """Command handlers for the bot"""
    
    def __init__(self, bot, db, subscription_service):
        self.bot = bot
        self.db = db
        self.subscription_service = subscription_service
    
    async def cmd_start(self, message: types.Message):
        """Handle /start command"""
        user_id = message.from_user.id
        username = message.from_user.username or message.from_user.first_name
        
        try:
            if not self.db:
                await message.answer(ERROR_DATABASE_CONNECTION)
                return
            
            try:
                user_id_db = self.db.users.create_user_with_telegram_id(username, user_id)
                logger.info(f"New user created: {username} with Telegram ID: {user_id}")
                is_new_user = True
            except Exception as e:
                logger.info(f"User {username} with Telegram ID {user_id} already exists")
                is_new_user = False
            
            await self._send_welcome_message(message.chat.id, is_new_user=is_new_user)
                
        except Exception as e:
            logger.error(f"Error in start command: {e}")
            await message.answer(ERROR_GENERAL)
    
    async def _send_welcome_message(self, chat_id: int, is_new_user: bool = True):
        """Send welcome message"""
        welcome_text = WELCOME_NEW_USER
        
        if is_new_user:
            keyboard = create_welcome_keyboard(is_new_user=True)
        else:
            user = self.db.users.get_user_by_telegram_id(chat_id)
            if user:
                if user['trial_used'] and not user['is_paid']:
                    welcome_text = WELCOME_TRIAL_EXPIRED
                    keyboard = create_welcome_keyboard(trial_expired=True)
                elif not user['trial_used']:
                    keyboard = create_welcome_keyboard(is_new_user=True)
                else:
                    welcome_text = WELCOME_PAID_USER
                    keyboard = create_welcome_keyboard(is_paid=True)
            else:
                keyboard = create_welcome_keyboard(is_new_user=True)
        
        await self.bot.send_message(chat_id, welcome_text, parse_mode="Markdown", reply_markup=keyboard)
    
    async def cmd_profile(self, message: types.Message):
        """Handle profile command"""
        user_id = message.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if user:
                stats = self.db.analytics.get_user_statistics(user['id'])
                subscription_info = self.subscription_service.get_subscription_info(user['id'])
                subscription_status = self.subscription_service.check_subscription_status(user['id'])

                profile_text = format_user_profile(user, subscription_info, stats)
                
                keyboard = create_profile_keyboard(
                    subscription_status['status'], 
                    subscription_status.get('trial_used', False)
                )
                
                await message.answer(profile_text, parse_mode="Markdown", reply_markup=keyboard)
            else:
                await message.answer(ERROR_USER_NOT_FOUND)
                
        except Exception as e:
            logger.error(f"Profile retrieval error: {e}")
            await message.answer(ERROR_GENERAL)
    
    async def cmd_knowledge_base(self, message: types.Message):
        """Handle knowledge base command"""
        user_id = message.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await message.answer(ERROR_USER_NOT_FOUND)
                return
            
            knowledge = self.db.knowledge_bases.get_knowledge_base(user['id'])
            
            if knowledge:
                knowledge_text = format_knowledge_base_info(knowledge)
                keyboard = create_knowledge_base_keyboard(has_knowledge=True)
            else:
                knowledge_text = KNOWLEDGE_BASE_EMPTY
                keyboard = create_knowledge_base_keyboard(has_knowledge=False)
            
            await message.answer(knowledge_text, parse_mode="Markdown", reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Knowledge base retrieval error: {e}")
            await message.answer(ERROR_GENERAL)
    
    async def cmd_social_networks(self, message: types.Message):
        """Handle social networks command"""
        await message.answer("Функция в разработке", reply_markup=create_main_menu())
    
    async def cmd_posts(self, message: types.Message):
        """Handle posts command"""
        await message.answer("Функция в разработке", reply_markup=create_main_menu())
    
    async def cmd_planning(self, message: types.Message):
        """Handle planning command"""
        await message.answer("Функция в разработке", reply_markup=create_main_menu())

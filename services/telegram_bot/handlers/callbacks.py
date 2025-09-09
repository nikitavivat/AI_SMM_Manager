"""
Callback handlers for Telegram bot
"""

import logging
from aiogram import types
from aiogram.fsm.context import FSMContext

from core.messages import (
    SUBSCRIPTION_TRIAL_ACTIVATED, SUBSCRIPTION_PAYMENT_SUCCESS,
    ERROR_GENERAL, ADD_KNOWLEDGE_TEXT
)
from services.telegram_bot.keyboards import create_main_menu, create_cancel_keyboard
from services.telegram_bot.utils import edit_or_send_message
from services.telegram_bot.states import UserStates

logger = logging.getLogger(__name__)


class CallbackHandlers:
    """Callback handlers for the bot"""
    
    def __init__(self, bot, db, subscription_service):
        self.bot = bot
        self.db = db
        self.subscription_service = subscription_service
    
    async def cb_start_trial(self, callback: types.CallbackQuery):
        """Handle trial start callback"""
        user_id = callback.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await callback.answer("Пользователь не найден")
                return
            
            if not user['trial_used']:
                success = self.subscription_service.activate_trial(user['id'])
                if success:
                    trial_text = SUBSCRIPTION_TRIAL_ACTIVATED
                    main_menu = create_main_menu()
                    
                    await edit_or_send_message(callback, trial_text, parse_mode="Markdown")
                    await callback.message.answer("Используйте кнопки ниже:", reply_markup=main_menu)
                    await callback.answer("Пробный период активирован!")
                else:
                    await callback.answer("Ошибка активации пробного периода", show_alert=True)
            else:
                await callback.answer("Пробный период уже использован", show_alert=True)
                
        except Exception as e:
            logger.error(f"Trial activation error: {e}")
            await callback.answer("Произошла ошибка", show_alert=True)
    
    async def cb_pay_subscription(self, callback: types.CallbackQuery):
        """Handle subscription payment callback"""
        user_id = callback.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await callback.answer("Пользователь не найден")
                return
            
            # Here you would integrate with payment system
            # For now, just simulate successful payment
            success = self.subscription_service.activate_subscription(user['id'])
            if success:
                payment_text = SUBSCRIPTION_PAYMENT_SUCCESS
                main_menu = create_main_menu()
                
                await edit_or_send_message(callback, payment_text, parse_mode="Markdown")
                await callback.message.answer("Используйте кнопки ниже:", reply_markup=main_menu)
                await callback.answer("Подписка оформлена!")
            else:
                await callback.answer("Ошибка оформления подписки", show_alert=True)
                
        except Exception as e:
            logger.error(f"Subscription payment error: {e}")
            await callback.answer("Произошла ошибка", show_alert=True)
    
    async def cb_add_knowledge(self, callback: types.CallbackQuery, state: FSMContext):
        """Handle add knowledge callback"""
        await state.set_state(UserStates.waiting_for_knowledge_file)
        
        keyboard = create_cancel_keyboard()
        await edit_or_send_message(callback, ADD_KNOWLEDGE_TEXT, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer()
    
    async def cb_view_knowledge(self, callback: types.CallbackQuery):
        """Handle view knowledge callback"""
        user_id = callback.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await callback.answer("Пользователь не найден")
                return
            
            knowledge = self.db.knowledge_bases.get_knowledge_base(user['id'])
            if knowledge:
                # Send knowledge as document
                from aiogram.types import BufferedInputFile
                
                file_content = knowledge['knowledge_text'].encode('utf-8')
                file = BufferedInputFile(file_content, filename="knowledge_base.txt")
                
                await callback.message.answer_document(file, caption="Ваша база знаний")
                await callback.answer("Файл отправлен!")
            else:
                await callback.answer("База знаний не найдена", show_alert=True)
                
        except Exception as e:
            logger.error(f"Knowledge view error: {e}")
            await callback.answer("Произошла ошибка", show_alert=True)
    
    async def cb_delete_knowledge(self, callback: types.CallbackQuery):
        """Handle delete knowledge callback"""
        user_id = callback.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await callback.answer("Пользователь не найден")
                return
            
            success = self.db.knowledge_bases.delete_knowledge_base(user['id'])
            if success:
                delete_text = "База знаний удалена!"
                keyboard = create_cancel_keyboard()
                
                await edit_or_send_message(callback, delete_text, reply_markup=keyboard)
                await callback.message.answer("База знаний удалена!")
                await callback.answer("База знаний удалена!")
            else:
                await callback.answer("Ошибка удаления базы знаний", show_alert=True)
                
        except Exception as e:
            logger.error(f"Knowledge deletion error: {e}")
            await callback.answer("Произошла ошибка", show_alert=True)
    
    async def cb_back_to_main(self, callback: types.CallbackQuery, state: FSMContext):
        """Handle back to main menu callback"""
        await state.clear()
        main_menu = create_main_menu()
        
        await edit_or_send_message(callback, "Главное меню", reply_markup=main_menu)
        await callback.answer()
    
    async def cb_toggle_safe_mode(self, callback: types.CallbackQuery):
        """Handle safe mode toggle callback"""
        user_id = callback.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if user:
                current_mode = user.get('safe_mode', True)
                new_mode = not current_mode
                
                self.db.users.update_user(user['id'], {'safe_mode': new_mode})
                
                status = "включен" if new_mode else "выключен"
                await callback.answer(f"Безопасный режим {status}")
            else:
                await callback.answer("Пользователь не найден")
                
        except Exception as e:
            logger.error(f"Safe mode toggle error: {e}")
            await callback.answer("Произошла ошибка")
    
    async def cb_subscription_info(self, callback: types.CallbackQuery):
        """Handle subscription info callback"""
        user_id = callback.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if user:
                subscription_info = self.subscription_service.get_subscription_info(user['id'])
                await callback.answer(subscription_info, show_alert=True)
            else:
                await callback.answer("Пользователь не найден")
                
        except Exception as e:
            logger.error(f"Subscription info error: {e}")
            await callback.answer("Произошла ошибка")
    
    async def cb_my_content_plan(self, callback: types.CallbackQuery):
        """Handle content plan callback"""
        await callback.answer("Функция в разработке", show_alert=True)

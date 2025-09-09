"""
Message handlers for Telegram bot
"""

import logging
import os
from aiogram import types
from aiogram.fsm.context import FSMContext

from core.messages import ERROR_USER_NOT_FOUND, ERROR_FILE_UPLOAD, ERROR_INVALID_FILE
from services.telegram_bot.states import UserStates
from services.telegram_bot.keyboards import create_main_menu

logger = logging.getLogger(__name__)


class MessageHandlers:
    """Message handlers for the bot"""
    
    def __init__(self, bot, db):
        self.bot = bot
        self.db = db
    
    async def handle_document(self, message: types.Message, state: FSMContext):
        """Handle document upload"""
        current_state = await state.get_state()
        
        if current_state == UserStates.waiting_for_knowledge_file:
            await self._handle_knowledge_file(message, state)
        else:
            await message.answer("Функция в разработке")
    
    async def _handle_knowledge_file(self, message: types.Message, state: FSMContext):
        """Handle knowledge base file upload"""
        user_id = message.from_user.id
        
        try:
            if not message.document:
                await message.answer(ERROR_INVALID_FILE)
                return
            
            if not message.document.file_name.endswith('.txt'):
                await message.answer(ERROR_INVALID_FILE)
                return
            
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await message.answer(ERROR_USER_NOT_FOUND)
                return
            
            # Download file
            file_info = await self.bot.get_file(message.document.file_id)
            downloaded_file = await self.bot.download_file(file_info.file_path)
            
            # Read file content
            file_content = downloaded_file.read().decode('utf-8')
            
            # Save to database
            success = self.db.knowledge_bases.create_or_update_knowledge_base(
                user['id'], 
                file_content, 
                message.document.file_name
            )
            
            if success:
                await state.clear()
                await message.answer("База знаний успешно сохранена!", reply_markup=create_main_menu())
            else:
                await message.answer("Ошибка сохранения базы знаний")
                
        except Exception as e:
            logger.error(f"Knowledge file handling error: {e}")
            await message.answer(ERROR_FILE_UPLOAD)
            await state.clear()
    
    async def handle_text(self, message: types.Message, state: FSMContext):
        """Handle text messages"""
        current_state = await state.get_state()
        
        if current_state == UserStates.waiting_for_knowledge_file:
            await self._handle_knowledge_text(message, state)
        else:
            await self.handle_general_message(message, state)
    
    async def _handle_knowledge_text(self, message: types.Message, state: FSMContext):
        """Handle knowledge base text input"""
        user_id = message.from_user.id
        
        try:
            user = self.db.users.get_user_by_telegram_id(user_id)
            if not user:
                await message.answer(ERROR_USER_NOT_FOUND)
                return
            
            # Save text as knowledge base
            success = self.db.knowledge_bases.create_or_update_knowledge_base(
                user['id'], 
                message.text, 
                "knowledge.txt"
            )
            
            if success:
                await state.clear()
                await message.answer("База знаний успешно сохранена!", reply_markup=create_main_menu())
            else:
                await message.answer("Ошибка сохранения базы знаний")
                
        except Exception as e:
            logger.error(f"Knowledge text handling error: {e}")
            await message.answer(ERROR_FILE_UPLOAD)
            await state.clear()
    
    async def handle_general_message(self, message: types.Message, state: FSMContext):
        """Handle general messages when not in FSM state"""
        current_state = await state.get_state()
        
        if current_state is None:
            # User is not in any FSM state, handle as general message
            await message.answer("Используйте меню для навигации", reply_markup=create_main_menu())
        else:
            # User is in FSM state but message doesn't match any handler
            await message.answer("Пожалуйста, следуйте инструкциям или отмените операцию")

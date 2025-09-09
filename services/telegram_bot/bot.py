"""
SMM Manager Telegram Bot
Main bot class with modular structure
"""

import asyncio
import logging
import os
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from core.database.database_manager import DatabaseFacade
from core.config.settings import DATABASE_URL
from services.ai_service.gpt_client import GPTClient
from services.social_media.content_generator import ContentGenerator
from services.scheduler.post_scheduler import PostScheduler
from services.content_planning.content_plan_service import ContentPlanService
from services.scheduler.content_plan_scheduler import ContentPlanScheduler
from services.payment_service.yookassa_client import YooKassaClient
from services.payment_service.subscription import SubscriptionService

# Import handlers
from services.telegram_bot.handlers.commands import CommandHandlers
from services.telegram_bot.handlers.callbacks import CallbackHandlers
from services.telegram_bot.handlers.messages import MessageHandlers
from services.telegram_bot.filters import TextFilter
from services.telegram_bot.states import UserStates

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class SMMBot:
    """Main Telegram bot class for SMM management"""
    
    def __init__(self):
        """Initialize bot with all services"""
        self.bot = Bot(token=BOT_TOKEN)
        self.storage = MemoryStorage()
        self.dp = Dispatcher(storage=self.storage)
        
        # Initialize database
        try:
            self.db = DatabaseFacade(DATABASE_URL)
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            self.db = None
        
        # Initialize services
        self.gpt_client = GPTClient(OPENAI_API_KEY)
        self.content_generator = ContentGenerator(self.gpt_client)
        self.post_scheduler = PostScheduler(self.bot, self.db, asyncio.get_event_loop())
        self.content_plan_service = ContentPlanService(self.gpt_client, self.db)
        self.content_plan_scheduler = ContentPlanScheduler(self.db, self.gpt_client)
        self.yookassa_client = YooKassaClient()
        self.subscription_service = SubscriptionService(self.db)
        
        # Initialize handlers
        self.command_handlers = CommandHandlers(self.bot, self.db, self.subscription_service)
        self.callback_handlers = CallbackHandlers(self.bot, self.db, self.subscription_service)
        self.message_handlers = MessageHandlers(self.bot, self.db)
        
        # Register handlers
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all handlers"""
        # Command handlers
        self.dp.message.register(self.command_handlers.cmd_start, lambda m: m.text == "/start")
        self.dp.message.register(self.command_handlers.cmd_profile, TextFilter("Профиль"))
        self.dp.message.register(self.command_handlers.cmd_knowledge_base, TextFilter("База знаний"))
        self.dp.message.register(self.command_handlers.cmd_social_networks, TextFilter("Соц сети"))
        self.dp.message.register(self.command_handlers.cmd_posts, TextFilter("Посты"))
        self.dp.message.register(self.command_handlers.cmd_planning, TextFilter("Планирование"))
        
        # Callback handlers
        self.dp.callback_query.register(self.callback_handlers.cb_start_trial, lambda c: c.data == "start_trial")
        self.dp.callback_query.register(self.callback_handlers.cb_pay_subscription, lambda c: c.data == "pay_subscription")
        self.dp.callback_query.register(self.callback_handlers.cb_add_knowledge, lambda c: c.data == "add_knowledge")
        self.dp.callback_query.register(self.callback_handlers.cb_view_knowledge, lambda c: c.data == "view_knowledge")
        self.dp.callback_query.register(self.callback_handlers.cb_delete_knowledge, lambda c: c.data == "delete_knowledge")
        self.dp.callback_query.register(self.callback_handlers.cb_back_to_main, lambda c: c.data == "back_to_main")
        self.dp.callback_query.register(self.callback_handlers.cb_toggle_safe_mode, lambda c: c.data == "toggle_safe_mode")
        self.dp.callback_query.register(self.callback_handlers.cb_subscription_info, lambda c: c.data == "subscription_info")
        self.dp.callback_query.register(self.callback_handlers.cb_my_content_plan, lambda c: c.data == "my_content_plan")
        
        # Message handlers
        self.dp.message.register(self.message_handlers.handle_document, lambda m: m.document is not None)
        self.dp.message.register(self.message_handlers.handle_text, lambda m: m.text and not m.text.startswith('/'))
    
    async def start(self):
        """Start the bot"""
        try:
            logger.info("Starting SMM Manager Bot...")
            await self.dp.start_polling(self.bot)
        except Exception as e:
            logger.error(f"Bot startup error: {e}")
            raise
    
    async def stop(self):
        """Stop the bot"""
        try:
            await self.dp.stop_polling()
            if self.db:
                self.db.close()
            logger.info("Bot stopped")
        except Exception as e:
            logger.error(f"Bot stop error: {e}")


async def main():
    """Main function"""
    bot = SMMBot()
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    finally:
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())

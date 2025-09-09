#!/usr/bin/env python3
"""
SMM Manager Bot Runner
Telegram Bot for Social Media Management
"""

import asyncio
import logging
import sys
import os

sys.path.append(os.path.dirname(__file__))

from services.telegram_bot.bot import SMMBot

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """Main bot startup function"""
    try:
        os.makedirs('logs', exist_ok=True)
        
        logger.info("Starting SMM Manager Bot...")
        
        bot = SMMBot()
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Critical error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())

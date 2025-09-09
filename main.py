"""
SMM Manager - Main Application Entry Point
Social Media Management System
"""

import asyncio
import logging
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(__file__))

from services.telegram_bot.bot import SMMBot

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Main application entry point"""
    try:
        logger.info("Starting SMM Manager...")
        
        bot = SMMBot()
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

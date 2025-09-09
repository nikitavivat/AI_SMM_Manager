"""
Custom filters for Telegram bot
"""

from aiogram.filters.base import Filter
from aiogram.types import Message


class TextFilter(Filter):
    """Filter for exact text match"""
    
    def __init__(self, text: str):
        self.text = text
    
    async def __call__(self, message: Message) -> bool:
        return message.text == self.text

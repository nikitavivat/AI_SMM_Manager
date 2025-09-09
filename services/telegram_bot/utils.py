"""
Utility functions for Telegram bot
"""

import re
from aiogram.types import CallbackQuery, Message


def html_to_markdown(html_text: str) -> str:
    """Convert HTML markup to Markdown for Telegram display"""
    if not html_text:
        return html_text
    
    # Process links BEFORE other tags
    link_pattern = r'<a\s+href=["\']([^"\']+)["\'][^>]*>([^<]+)</a>'
    text = re.sub(link_pattern, r'[\2](\1)', html_text)
    
    # Convert formatting tags
    text = text.replace('<b>', '*').replace('</b>', '*')
    text = text.replace('<strong>', '*').replace('</strong>', '*')
    text = text.replace('<i>', '_').replace('</i>', '_')
    text = text.replace('<em>', '_').replace('</em>', '_')
    
    # Process line breaks
    text = text.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    
    # Remove remaining HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Escape special Markdown characters
    text = text.replace('*', '\\*').replace('_', '\\_').replace('[', '\\[').replace(']', '\\]')
    text = text.replace('(', '\\(').replace(')', '\\)').replace('`', '\\`')
    
    return text


async def edit_or_send_message(callback: CallbackQuery, text: str, reply_markup=None, parse_mode="Markdown"):
    """Universal function for editing or sending message"""
    try:
        if callback.message.text:
            await callback.message.edit_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
        else:
            await callback.message.delete()
            await callback.message.answer(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception as e:
        try:
            await callback.message.delete()
        except:
            pass
        await callback.message.answer(text, parse_mode=parse_mode, reply_markup=reply_markup)


def format_user_profile(user_data: dict, subscription_info: str, stats: dict = None) -> str:
    """Format user profile text"""
    stats = stats or {}
    
    profile_text = f"""
**Профиль пользователя**

ID: {user_data['id']}
Имя: {user_data['username']}
Дата регистрации: {user_data['created_at'].strftime('%d.%m.%Y')}
Статус: {subscription_info}
Всего заплачено: {user_data['total_paid']} ₽

**Статистика:**
• Всего постов: {stats.get('total_posts', 0)}
• Ожидающих постов: {stats.get('pending_posts', 0)}
"""
    
    if user_data.get('last_payment_date'):
        profile_text += f"• Последний платеж: {user_data['last_payment_date'].strftime('%d.%m.%Y')}\n"
    
    return profile_text


def format_knowledge_base_info(knowledge_data: dict) -> str:
    """Format knowledge base information"""
    return f"""
**База знаний**

База знаний настроена

Файл: {knowledge_data.get('filename', 'knowledge.txt')}
Размер: {len(knowledge_data['knowledge_text'])} байт
Дата загрузки: {knowledge_data['updated_at'].strftime('%d.%m.%Y %H:%M')}
"""

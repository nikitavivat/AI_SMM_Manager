"""
Keyboard layouts for Telegram bot
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from core.messages import (
    BUTTON_MAIN_MENU, BUTTON_PROFILE, BUTTON_KNOWLEDGE_BASE, BUTTON_SOCIAL_NETWORKS,
    BUTTON_POSTS, BUTTON_PLANNING, BUTTON_ADD_KNOWLEDGE, BUTTON_VIEW_KNOWLEDGE,
    BUTTON_DELETE_KNOWLEDGE, BUTTON_CANCEL, BUTTON_START_TRIAL, BUTTON_PAY_SUBSCRIPTION
)


def create_main_menu() -> ReplyKeyboardMarkup:
    """Create main menu keyboard"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BUTTON_PROFILE)],
            [KeyboardButton(text=BUTTON_KNOWLEDGE_BASE)],
            [KeyboardButton(text=BUTTON_SOCIAL_NETWORKS)],
            [KeyboardButton(text=BUTTON_POSTS)],
            [KeyboardButton(text=BUTTON_PLANNING)]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите раздел"
    )


def create_knowledge_base_keyboard(has_knowledge: bool = False) -> InlineKeyboardMarkup:
    """Create knowledge base keyboard"""
    keyboard_buttons = [
        [InlineKeyboardButton(text=BUTTON_ADD_KNOWLEDGE, callback_data="add_knowledge")]
    ]
    
    if has_knowledge:
        keyboard_buttons.extend([
            [InlineKeyboardButton(text=BUTTON_VIEW_KNOWLEDGE, callback_data="view_knowledge")],
            [InlineKeyboardButton(text=BUTTON_DELETE_KNOWLEDGE, callback_data="delete_knowledge")]
        ])
    
    keyboard_buttons.append([InlineKeyboardButton(text=BUTTON_MAIN_MENU, callback_data="back_to_main")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)


def create_welcome_keyboard(is_new_user: bool = True, trial_expired: bool = False, is_paid: bool = False) -> InlineKeyboardMarkup:
    """Create welcome keyboard based on user status"""
    if is_new_user or not trial_expired:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=BUTTON_START_TRIAL, callback_data="start_trial")]
        ])
    elif trial_expired and not is_paid:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=BUTTON_PAY_SUBSCRIPTION, callback_data="pay_subscription")]
        ])
    else:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=BUTTON_MAIN_MENU, callback_data="back_to_main")]
        ])


def create_cancel_keyboard() -> InlineKeyboardMarkup:
    """Create cancel keyboard"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=BUTTON_CANCEL, callback_data="back_to_main")]
    ])


def create_profile_keyboard(subscription_status: str, trial_used: bool = False) -> InlineKeyboardMarkup:
    """Create profile keyboard based on subscription status"""
    keyboard_buttons = []
    
    if subscription_status == 'trial' and not trial_used:
        keyboard_buttons.append([InlineKeyboardButton(text=BUTTON_START_TRIAL, callback_data="start_trial")])
    elif subscription_status == 'expired' or (subscription_status == 'trial' and trial_used):
        keyboard_buttons.append([InlineKeyboardButton(text=BUTTON_PAY_SUBSCRIPTION, callback_data="pay_subscription")])
    
    keyboard_buttons.extend([
        [InlineKeyboardButton(text="Безопасный режим: Включен", callback_data="toggle_safe_mode")],
        [InlineKeyboardButton(text="Информация о подписке", callback_data="subscription_info")],
        [InlineKeyboardButton(text="Мой контент план", callback_data="my_content_plan")],
        [InlineKeyboardButton(text=BUTTON_MAIN_MENU, callback_data="back_to_main")]
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

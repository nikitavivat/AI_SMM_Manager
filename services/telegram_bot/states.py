"""
User states for FSM (Finite State Machine)
"""

from aiogram.fsm.state import State, StatesGroup


class UserStates(StatesGroup):
    """User states for FSM"""
    waiting_for_knowledge_file = State()
    waiting_for_post_date = State()
    waiting_for_post_theme = State()
    waiting_for_post_photo = State()
    waiting_for_post_text = State()
    waiting_for_post_time = State()
    waiting_for_telegram_channel = State()
    viewing_posts = State()
    waiting_for_content_plan_days = State()
    waiting_for_content_plan_edit = State()
    waiting_for_free_input = State()
    waiting_for_content_plan_info = State()
    waiting_for_edit_text = State()
    waiting_for_regenerate_text = State()
    waiting_for_edit_photo = State()
    waiting_for_regenerate_photo = State()
    waiting_for_change_time = State()
    waiting_for_payment_email = State()
    waiting_for_excel_upload = State()
    waiting_for_delete_posts_decision = State()

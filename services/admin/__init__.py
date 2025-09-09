# Модуль веб-админки для управления базой данных
# Простой интерфейс с аутентификацией для редактирования всех таблиц

from .web_admin import WebAdmin
from .admin_app import app, run_admin

__all__ = ['WebAdmin', 'app', 'run_admin']

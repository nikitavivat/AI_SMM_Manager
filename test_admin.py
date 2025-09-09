#!/usr/bin/env python3
# Тестирование веб-админки

import os
import sys
from pathlib import Path

# Добавляем корневую директорию в путь
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_admin_import():
    """Тест импорта модулей админки"""
    try:
        from services.admin.web_admin import WebAdmin
        from services.admin.admin_app import app
        print("✅ Модули админки успешно импортированы")
        return True
    except Exception as e:
        print(f"❌ Ошибка импорта модулей админки: {e}")
        return False

def test_admin_initialization():
    """Тест инициализации админки"""
    try:
        from services.admin.web_admin import WebAdmin
        admin = WebAdmin()
        print("✅ Админка успешно инициализирована")
        print(f"   Пароль: {admin.ADMIN_PASSWORD}")
        return True
    except Exception as e:
        print(f"❌ Ошибка инициализации админки: {e}")
        return False

def test_authentication():
    """Тест аутентификации"""
    try:
        from services.admin.web_admin import WebAdmin
        admin = WebAdmin()
        
        # Тест правильного пароля
        if admin.authenticate("vivat191205aismm3000"):
            print("✅ Аутентификация с правильным паролем работает")
        else:
            print("❌ Аутентификация с правильным паролем не работает")
            return False
        
        # Тест неправильного пароля
        if not admin.authenticate("wrong_password"):
            print("✅ Аутентификация с неправильным паролем корректно отклонена")
        else:
            print("❌ Аутентификация с неправильным паролем не отклонена")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Ошибка тестирования аутентификации: {e}")
        return False

def main():
    """Главная функция тестирования"""
    print("🧪 ТЕСТИРОВАНИЕ ВЕБ-АДМИНКИ")
    print("=" * 50)
    
    tests = [
        ("Импорт модулей", test_admin_import),
        ("Инициализация", test_admin_initialization),
        ("Аутентификация", test_authentication),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"   Тест провален!")
    
    print("\n" + "=" * 50)
    print(f"📊 РЕЗУЛЬТАТЫ: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно!")
        print("\n🚀 Для запуска админки выполните:")
        print("   python run_admin.py")
    else:
        print("⚠️  Некоторые тесты провалены. Проверьте настройки.")
        sys.exit(1)

if __name__ == '__main__':
    main()

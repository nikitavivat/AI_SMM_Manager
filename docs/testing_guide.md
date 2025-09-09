# Руководство по тестированию AI SMM Менеджера

## Стратегия тестирования

### Уровни тестирования
1. **Модульные тесты** - тестирование отдельных функций
2. **Интеграционные тесты** - тестирование взаимодействия компонентов
3. **Системные тесты** - тестирование всей системы
4. **Приемочные тесты** - тестирование бизнес-требований

### Типы тестирования
- **Функциональное** - проверка работоспособности функций
- **Нефункциональное** - производительность, безопасность, надежность
- **Автоматизированное** - автоматическое выполнение тестов
- **Ручное** - тестирование пользовательского интерфейса

## Модульные тесты

### Структура тестов
```
tests/
├── unit/                    # Модульные тесты
│   ├── test_models.py      # Тесты моделей данных
│   ├── test_services.py    # Тесты сервисов
│   ├── test_api.py         # Тесты API
│   └── test_utils.py       # Тесты утилит
├── integration/             # Интеграционные тесты
│   ├── test_database.py    # Тесты БД
│   ├── test_external.py    # Тесты внешних API
│   └── test_workflows.py   # Тесты рабочих процессов
└── fixtures/                # Тестовые данные
    ├── test_users.json     # Тестовые пользователи
    ├── test_posts.json     # Тестовые посты
    └── test_config.py      # Тестовая конфигурация
```

### Пример модульного теста
```python
import unittest
from unittest.mock import Mock, patch
from core.models.user import User
from services.payment_service.subscription import SubscriptionService

class TestSubscriptionService(unittest.TestCase):
    
    def setUp(self):
        self.user = User(
            id=1,
            telegram_id="123456789",
            username="test_user",
            subscription_status="basic"
        )
        self.subscription_service = SubscriptionService()
    
    def test_upgrade_subscription(self):
        """Тест обновления подписки пользователя"""
        with patch('services.payment_service.yookassa_client.YooKassaClient.create_payment') as mock_payment:
            mock_payment.return_value = {"id": "test_payment_id", "status": "pending"}
            
            result = self.subscription_service.upgrade_subscription(
                user=self.user,
                plan_name="premium"
            )
            
            self.assertEqual(result["status"], "pending")
            self.assertEqual(result["payment_id"], "test_payment_id")
    
    def test_subscription_expired(self):
        """Тест проверки истечения подписки"""
        expired_user = User(
            id=2,
            telegram_id="987654321",
            username="expired_user",
            subscription_status="expired"
        )
        
        is_expired = self.subscription_service.check_subscription_expired(expired_user)
        self.assertTrue(is_expired)
```

## Интеграционные тесты

### Тестирование базы данных
```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.database.connection import get_database_url
from core.models.user import User

class TestDatabaseIntegration:
    
    @pytest.fixture(scope="function")
    def db_session(self):
        """Создание тестовой сессии БД"""
        engine = create_engine(get_database_url() + "_test")
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        # Создание таблиц
        Base.metadata.create_all(bind=engine)
        
        session = TestingSessionLocal()
        yield session
        
        # Очистка после теста
        session.close()
        Base.metadata.drop_all(bind=engine)
    
    def test_user_creation(self, db_session):
        """Тест создания пользователя в БД"""
        user = User(
            telegram_id="123456789",
            username="test_user",
            email="test@example.com"
        )
        
        db_session.add(user)
        db_session.commit()
        
        # Проверка сохранения
        saved_user = db_session.query(User).filter_by(telegram_id="123456789").first()
        self.assertIsNotNone(saved_user)
        self.assertEqual(saved_user.username, "test_user")
```

### Тестирование внешних API
```python
import pytest
from unittest.mock import patch
from services.social_media.instagram_service import InstagramService

class TestInstagramIntegration:
    
    def test_instagram_post_creation(self):
        """Тест создания поста в Instagram"""
        with patch('requests.post') as mock_post:
            mock_post.return_value.status_code = 200
            mock_post.return_value.json.return_value = {
                "id": "test_post_id",
                "status": "published"
            }
            
            instagram_service = InstagramService()
            result = instagram_service.create_post(
                account_id="test_account",
                content="Test post content",
                media_files=["test_image.jpg"]
            )
            
            self.assertEqual(result["status"], "published")
            self.assertEqual(result["post_id"], "test_post_id")
    
    def test_instagram_api_error(self):
        """Тест обработки ошибок Instagram API"""
        with patch('requests.post') as mock_post:
            mock_post.side_effect = Exception("API Error")
            
            instagram_service = InstagramService()
            
            with self.assertRaises(Exception):
                instagram_service.create_post(
                    account_id="test_account",
                    content="Test post"
                )
```

## Системные тесты

### Тестирование Telegram бота
```python
import pytest
from unittest.mock import Mock
from services.telegram_bot.bot import TelegramBot

class TestTelegramBot:
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.bot = TelegramBot()
        self.mock_update = Mock()
        self.mock_context = Mock()
    
    def test_start_command(self):
        """Тест команды /start"""
        self.mock_update.message.text = "/start"
        self.mock_update.effective_user.id = 123456789
        
        # Выполнение команды
        self.bot.handle_start(self.mock_update, self.mock_context)
        
        # Проверка ответа
        self.mock_context.bot.send_message.assert_called_once()
        args, kwargs = self.mock_context.bot.send_message.call_args
        self.assertIn("Добро пожаловать", kwargs["text"])
    
    def test_account_connection_flow(self):
        """Тест процесса подключения аккаунта"""
        # Симуляция диалога подключения
        self.mock_update.message.text = "Подключить аккаунт"
        self.bot.handle_account_connection(self.mock_update, self.mock_context)
        
        # Проверка показа клавиатуры выбора платформы
        self.mock_context.bot.send_message.assert_called()
        args, kwargs = self.mock_context.bot.send_message.call_args
        self.assertIn("Выберите платформу", kwargs["text"])
```

### Тестирование API endpoints
```python
import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

class TestAPIEndpoints:
    
    def test_health_check(self):
        """Тест проверки здоровья API"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_user_registration(self):
        """Тест регистрации пользователя"""
        user_data = {
            "telegram_id": "123456789",
            "username": "test_user",
            "email": "test@example.com"
        }
        
        response = client.post("/auth/register", json=user_data)
        assert response.status_code == 201
        
        user = response.json()
        assert user["username"] == "test_user"
        assert user["telegram_id"] == "123456789"
    
    def test_unauthorized_access(self):
        """Тест доступа без авторизации"""
        response = client.get("/users/profile")
        assert response.status_code == 401
```

## Тестирование производительности

### Нагрузочное тестирование
```python
import asyncio
import time
from locust import HttpUser, task, between

class AISMMUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Авторизация пользователя"""
        response = self.client.post("/auth/login", json={
            "telegram_id": "123456789"
        })
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task(3)
    def get_profile(self):
        """Получение профиля пользователя"""
        self.client.get("/users/profile", headers=self.headers)
    
    @task(2)
    def get_social_accounts(self):
        """Получение аккаунтов соцсетей"""
        self.client.get("/social/accounts", headers=self.headers)
    
    @task(1)
    def create_post(self):
        """Создание поста"""
        post_data = {
            "account_id": "1",
            "content": "Test post content",
            "hashtags": ["#test", "#smm"]
        }
        self.client.post("/social/posts", json=post_data, headers=self.headers)
```

### Тестирование базы данных
```python
import time
from core.database.connection import get_db_session
from core.models.post import Post

def test_database_performance():
    """Тест производительности базы данных"""
    start_time = time.time()
    
    with get_db_session() as session:
        # Тест запроса с большим количеством данных
        posts = session.query(Post).filter(
            Post.status == "published"
        ).limit(1000).all()
        
        query_time = time.time() - start_time
        
        # Проверка времени выполнения
        assert query_time < 1.0  # Запрос должен выполняться менее 1 секунды
        assert len(posts) <= 1000
```

## Тестирование безопасности

### Тестирование аутентификации
```python
def test_jwt_token_validation():
    """Тест валидации JWT токенов"""
    # Тест с неверным токеном
    response = client.get("/users/profile", headers={
        "Authorization": "Bearer invalid_token"
    })
    assert response.status_code == 401
    
    # Тест с истекшим токеном
    expired_token = create_expired_token()
    response = client.get("/users/profile", headers={
        "Authorization": f"Bearer {expired_token}"
    })
    assert response.status_code == 401

def test_rate_limiting():
    """Тест ограничения количества запросов"""
    # Отправка множества запросов
    for _ in range(101):  # Превышение лимита в 100 запросов в минуту
        response = client.get("/users/profile")
    
    # Последний запрос должен быть заблокирован
    assert response.status_code == 429
```

### Тестирование SQL инъекций
```python
def test_sql_injection_prevention():
    """Тест защиты от SQL инъекций"""
    malicious_input = "'; DROP TABLE users; --"
    
    response = client.post("/users/search", json={
        "query": malicious_input
    })
    
    # Запрос должен быть отклонен или обработан безопасно
    assert response.status_code in [400, 422]
```

## Автоматизированное тестирование

### CI/CD Pipeline
```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: aismm_test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov pytest-asyncio
    
    - name: Run tests
      run: |
        pytest tests/ --cov=core --cov=services --cov=api --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

### Запуск тестов
```bash
# Запуск всех тестов
pytest tests/

# Запуск с покрытием кода
pytest tests/ --cov=core --cov=services --cov=api --cov-report=html

# Запуск конкретного теста
pytest tests/unit/test_models.py::TestUser

# Запуск с подробным выводом
pytest tests/ -v

# Запуск только интеграционных тестов
pytest tests/integration/

# Запуск с параллельным выполнением
pytest tests/ -n auto
```

## Тестирование пользовательского интерфейса

### Тестирование Telegram бота
```python
def test_bot_keyboard_navigation():
    """Тест навигации по клавиатурам бота"""
    # Симуляция нажатия кнопки "Аккаунты соцсетей"
    response = bot.handle_button_click("social_accounts")
    
    # Проверка показа правильной клавиатуры
    assert "Подключить аккаунт" in response.keyboard
    assert "Мои аккаунты" in response.keyboard

def test_bot_file_upload():
    """Тест загрузки файлов в бота"""
    # Симуляция загрузки документа
    file_data = create_test_file("test_document.pdf")
    
    response = bot.handle_document_upload(file_data)
    
    # Проверка обработки файла
    assert response.status == "success"
    assert "документ успешно загружен" in response.message
```

## Тестирование ошибок и исключений

### Тестирование обработки ошибок
```python
def test_external_api_failure():
    """Тест обработки сбоев внешних API"""
    with patch('services.ai_service.gpt_client.OpenAIClient.generate_content') as mock_gpt:
        mock_gpt.side_effect = Exception("OpenAI API недоступен")
        
        response = client.post("/knowledge/generate", json={
            "base_id": "1",
            "prompt": "Создай пост о технологиях"
        })
        
        # Проверка корректной обработки ошибки
        assert response.status_code == 503
        assert "сервис временно недоступен" in response.json()["message"]

def test_database_connection_failure():
    """Тест обработки сбоев подключения к БД"""
    with patch('core.database.connection.get_db_session') as mock_session:
        mock_session.side_effect = Exception("Database connection failed")
        
        response = client.get("/users/profile")
        
        # Проверка корректной обработки ошибки
        assert response.status_code == 500
        assert "внутренняя ошибка сервера" in response.json()["message"]
```

## Метрики качества тестирования

### Покрытие кода
- **Цель**: минимум 80% покрытия кода
- **Критические модули**: минимум 90% покрытия
- **Отчеты**: автоматическая генерация отчетов

### Время выполнения тестов
- **Модульные тесты**: менее 30 секунд
- **Интеграционные тесты**: менее 5 минут
- **Системные тесты**: менее 15 минут

### Надежность тестов
- **Стабильность**: тесты должны проходить стабильно
- **Изоляция**: тесты не должны зависеть друг от друга
- **Воспроизводимость**: тесты должны давать одинаковые результаты

## Поддержка и обновление тестов

### Регулярное обновление
- Обновление тестов при изменении функциональности
- Добавление новых тестов для новых функций
- Рефакторинг устаревших тестов

### Документация тестов
- Описание назначения каждого теста
- Примеры использования тестируемых функций
- Инструкции по запуску и отладке

### Мониторинг качества
- Отслеживание покрытия кода
- Анализ времени выполнения тестов
- Выявление проблемных мест в коде

# GPT клиент для генерации контента
# Интеграция с OpenAI API для создания постов

import aiohttp
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class GPTClient:
    """Клиент для работы с OpenAI GPT API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.openai.com/v1/chat/completions"
    
    async def generate_restaurant_post(self, theme: str, knowledge_base: str = "", user_request: str = "") -> Dict[str, Any]:
        """
        Генерация поста для ресторанного бизнеса
        
        Args:
            theme: Тема поста
            knowledge_base: База знаний о ресторане/кафе
            user_request: Дополнительные пожелания пользователя
            
        Returns:
            Сгенерированный текст поста
        """
        
        # Получаем текущую дату и время
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%d.%m.%Y")
        current_time = current_datetime.strftime("%H:%M")
        current_weekday = current_datetime.strftime("%A")
        current_month = current_datetime.strftime("%B")
        
        system_prompt = f"""Ты - эксперт мирового класса по контент-маркетингу для ресторанного бизнеса и кафе, который все знает о нашем заведении. 
Твоя задача - создавать логически завершенные, продающие посты для социальных сетей Telegram.

ТЕКУЩАЯ ИНФОРМАЦИЯ:
- Дата: {current_date} ({current_weekday})
- Время: {current_time}
- Месяц: {current_month}

ОСНОВНЫЕ ПРИНЦИПЫ:
1. Логическая завершенность - каждый пост должен иметь полную структуру.
2. Эмоциональность - создавай посты, которые вызывают аппетит и желание посетить заведение
3. Визуальность - если требуется описывай блюда так, чтобы читатель мог их "увидеть" и "почувствовать"
4. Уникальность - подчеркивай особенности заведения, авторские рецепты, особую атмосферу
5. Призыв к действию - всегда включай четкую мотивацию к посещению или заказу
6. Сезонность - учитывай время года, праздники, актуальные тренды
7. Локальность - упоминай местоположение, особенности района
8. Актуальность - учитывай текущую дату и время при создании контента

СТРУКТУРА ПОСТА:
- Цепляющий заголовок/первая строка (создает интригу)
- Подробное описание блюда/услуги с акцентом на вкус, аромат, подачу
- Уникальные особенности (ингредиенты, способ приготовления, история, атмосфера)
- Конкретные детали (время приготовления, порции, особенности подачи)
- Создание атмосферы (интерьер, музыка, обслуживание, эмоции)
- Четкий призыв к действию (заказ, бронирование, посещение с конкретными шагами)
- Хештеги (2-3 релевантных для Telegram)

ТОН: Дружелюбный, аппетитный, профессиональный, но не формальный.
ДЛИНА: Максимум 1024 символа (включая пробелы) для Telegram caption.
ВАЖНО: Пост должен быть логически завершенным, содержательным и мотивирующим к действию!"""

        user_prompt = f"""
ТЕМА ПОСТА: {theme}

БАЗА ЗНАНИЙ О ЗАВЕДЕНИИ КОТОРУЮ ТЫ ДОЛЖЕН ИСПОЛЬЗОВАТЬ:
{knowledge_base if knowledge_base else "Информация о заведении не предоставлена"}

ДОПОЛНИТЕЛЬНЫЕ ПОЖЕЛАНИЯ:
{user_request if user_request else "Стандартный пост"}

Создай привлекательный пост для социальных сетей ресторана/кафе на тему "{theme}".
Пост должен быть аппетитным, продающим и мотивировать к посещению заведения.

ВАЖНО: Ответ должен быть в формате JSON:
{{
  "post_text": "Текст поста с HTML разметкой",
  "scheduled_date": "YYYY-MM-DD",
  "scheduled_time": "HH:MM",
  "photo_prompt": "Детальный промпт для генерации изображения"
}}

ПРАВИЛА:
1. Если в запросе указана дата/время - используй их.
2. Если дата/время не указаны -  используй оптимальное время для публикации поста отталкиваять от текущей даты.
3. post_text должен быть максимум 1024 символа
4. Используй HTML разметку: <b>жирный</b>, <i>курсив</i>, <a href="url">ссылка</a>
5. Для переносов строк используй \n (НЕ <br>!)
6. photo_prompt должен быть на английском языке, проработанный под конкретный пост и учитывающий базу знаний о заведении.
"""

        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": "gpt-5", 
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "max_tokens": 500,
                    "temperature": 0.8,  # Креативность
                    "top_p": 0.9
                }
                
                async with session.post(self.api_url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        content = result["choices"][0]["message"]["content"].strip()
                        
                        # Парсим JSON ответ
                        try:
                            # Убираем markdown блоки если есть
                            if content.startswith('```json'):
                                content = content[7:]  # убираем ```json
                            if content.startswith('```'):
                                content = content[3:]   # убираем ```
                            if content.endswith('```'):
                                content = content[:-3]  # убираем ```
                            
                            content = content.strip()
                            post_data = json.loads(content)
                            
                            # Возвращаем структурированные данные
                            return {
                                'post_text': post_data.get('post_text', ''),
                                'scheduled_date': post_data.get('scheduled_date', ''),
                                'scheduled_time': post_data.get('scheduled_time', ''),
                                'photo_prompt': post_data.get('photo_prompt', '')
                            }
                            
                        except json.JSONDecodeError as e:
                            logger.error(f"Ошибка парсинга JSON от GPT: {e}")
                            logger.error(f"Ответ GPT: {content}")
                            # Fallback - возвращаем только текст
                            return {
                                'post_text': content,
                                'scheduled_date': '',
                                'scheduled_time': '',
                                'photo_prompt': f"Restaurant post image for: {theme}"
                            }
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка GPT API: {response.status} - {error_text}")
                        return {
                            'post_text': "Извините, произошла ошибка при генерации поста. Попробуйте позже.",
                            'scheduled_date': '',
                            'scheduled_time': '',
                            'photo_prompt': ''
                        }
                        
        except Exception as e:
            logger.error(f"Ошибка при обращении к GPT API: {e}")
            return {
                'post_text': "Извините, произошла ошибка при генерации поста. Попробуйте позже.",
                'scheduled_date': '',
                'scheduled_time': '',
                'photo_prompt': ''
            }
    
    async def generate_content_plan(self, knowledge_base: str = "", period: str = "неделя") -> str:
        """
        Генерация контент-плана для ресторана
        
        Args:
            knowledge_base: База знаний о заведении
            period: Период планирования (неделя, месяц)
            
        Returns:
            Сгенерированный контент-план
        """
        # Получаем текущую дату и время
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%d.%m.%Y")
        current_time = current_datetime.strftime("%H:%M")
        current_weekday = current_datetime.strftime("%A")
        current_month = current_datetime.strftime("%B")
        
        system_prompt = f"""Ты - эксперт мирового класса по контент-планированию для ресторанного бизнеса.
Создавай структурированные контент-планы с учетом сезонности, праздников и трендов для ведения телеграм канала.

ТЕКУЩАЯ ИНФОРМАЦИЯ:
- Дата: {current_date} ({current_weekday})
- Время: {current_time}
- Месяц: {current_month}

ВАЖНО: Учитывай текущую дату и время при создании контент-плана. Создавай актуальный контент, который соответствует текущему сезону и времени года."""

        user_prompt = f"""
Создай контент-план для ресторана/кафе на {period}.

БАЗА ЗНАНИЙ О ЗАВЕДЕНИИ КОТОРУЮ ТЫ ДОЛЖЕН ИСПОЛЬЗОВАТЬ (ДАННЫЕ О ТОМ ЧТО ИМЕННО ЭТО ЗА РЕСТОРАН):
{knowledge_base if knowledge_base else "Информация о заведении не предоставлена"}

Включи:
- Темы постов для каждого дня
- Типы контента (блюда, атмосфера, события, акции)
- Рекомендации по времени публикации
- Хештеги для каждого поста (ПО НЕОБХАДИМСОТИ)
"""

        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": "gpt-5",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "max_tokens": 1000,
                    "temperature": 0.7
                }
                
                async with session.post(self.api_url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result["choices"][0]["message"]["content"].strip()
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка GPT API при генерации контент-плана: {response.status} - {error_text}")
                        return "Извините, произошла ошибка при генерации контент-плана."
                        
        except Exception as e:
            logger.error(f"Ошибка при генерации контент-плана: {e}")
            return "Извините, произошла ошибка при генерации контент-плана."
    
    async def process_post_command(self, user_request: str, user_posts: list, knowledge_base: str = "") -> Dict[str, Any]:
        """
        Обработка команд пользователя по постам (добавление/удаление)
        
        Args:
            user_request: Запрос пользователя
            user_posts: Список постов пользователя
            knowledge_base: База знаний о заведении
            
        Returns:
            Результат обработки команды
        """
        # Получаем текущую дату и время
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%d.%m.%Y")
        current_time = current_datetime.strftime("%H:%M")
        current_weekday = current_datetime.strftime("%A")
        current_month = current_datetime.strftime("%B")
        
        # Формируем информацию о постах пользователя
        posts_info = ""
        if user_posts:
            posts_info = "ПОСТЫ ПОЛЬЗОВАТЕЛЯ:\n"
            for post in user_posts:
                post_date = post['scheduled_datetime'].strftime("%d.%m.%Y %H:%M")
                posts_info += f"- ID: {post['id']}, Дата: {post_date}, Статус: {post['status']}, Текст: {post['post_text'][:100]}...\n"
        else:
            posts_info = "У пользователя пока нет запланированных постов."
        
        system_prompt = f"""Ты - помощник для управления постами в социальных сетях.
Твоя задача - анализировать запросы пользователя и определять, что нужно сделать с постами.

ТЕКУЩАЯ ИНФОРМАЦИЯ:
- Дата: {current_date} ({current_weekday})
- Время: {current_time}
- Месяц: {current_month}

{posts_info}

БАЗА ЗНАНИЙ О ЗАВЕДЕНИИ:
{knowledge_base if knowledge_base else "Информация о заведении не предоставлена"}

ЗАДАЧА:
Проанализируй запрос пользователя и определи:
1. Нужно ли добавить новые посты (add: true)
2. Нужно ли удалить существующие посты (add: false)
3. Или и то, и другое

ПРАВИЛА:
- Если пользователь просит создать/добавить пост - используй add: true
- Если пользователь просит отменить/удалить пост - используй add: false
- Если в одном запросе и добавление, и удаление - создай два объекта
- Для удаления указывай ID постов или критерии поиска
- Для добавления создавай полный контент поста

ФОРМАТ ОТВЕТА (ТОЛЬКО JSON):
{{
  "actions": [
    {{
      "add": true,
      "post_text": "Текст нового поста",
      "scheduled_date": "2024-01-15",
      "scheduled_time": "12:00",
      "photo_prompt": "Описание для генерации фото"
    }},
    {{
      "add": false,
      "cancel_criteria": {{
        "type": "date",
        "date": "2024-01-15"
      }},
      "post_ids": [1, 2, 3]
    }}
  ]
}}

КРИТЕРИИ УДАЛЕНИЯ:
- "date": удалить все посты на указанную дату
- "time": удалить пост на указанное время
- "content": удалить посты по содержанию (поиск по тексту)
- "datetime": удалить пост на конкретную дату и время
- "ids": удалить посты по конкретным ID
- "tomorrow": удалить все посты на завтра
- "after_tomorrow": удалить посты послезавтра
- "all": удалить все посты

ПРИМЕРЫ ТОЧЕЧНОГО УДАЛЕНИЯ:
- "Удали пост про акцию 1+1" → content: "акция 1+1"
- "Удали пост после завтра в 13:00" → datetime: "послезавтра 13:00"
- "Удали пост завтра в 15:30" → datetime: "завтра 15:30"
- "Удали все посты про скидки" → content: "скидки"
- "Удали пост в 14:00" → datetime: "сегодня 14:00" (если время еще не прошло)

ВАЖНЫЕ ПРАВИЛА ДЛЯ ДАТ:
- "завтра" = завтрашний день
- "послезавтра" = день после завтра
- "сегодня" = текущий день
- Всегда указывай время в формате ЧЧ:ММ
- Для datetime используй формат: "завтра 13:00", "послезавтра 15:30", "сегодня 18:00"

ВАЖНО: Отвечай ТОЛЬКО в формате JSON без дополнительного текста!"""

        user_prompt = f"""
ЗАПРОС ПОЛЬЗОВАТЕЛЯ: {user_request}

Проанализируй запрос и верни JSON с действиями.
"""

        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": "gpt-4o",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 2000
                }
                
                async with session.post(self.api_url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        content = result['choices'][0]['message']['content'].strip()
                        
                        # Убираем markdown блоки если есть
                        if content.startswith('```json'):
                            content = content[7:]
                        if content.endswith('```'):
                            content = content[:-3]
                        
                        # Парсим JSON
                        try:
                            parsed_result = json.loads(content)
                            return {
                                'success': True,
                                'data': parsed_result
                            }
                        except json.JSONDecodeError as e:
                            logger.error(f"Ошибка парсинга JSON от GPT: {e}")
                            return {
                                'success': False,
                                'error': f"Ошибка парсинга ответа: {e}"
                            }
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка API GPT: {response.status} - {error_text}")
                        return {
                            'success': False,
                            'error': f"Ошибка API: {response.status}"
                        }
                        
        except Exception as e:
            logger.error(f"Ошибка обработки команды постов: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def transcribe_audio(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Транскрибация аудио файла в текст с помощью OpenAI Whisper
        
        Args:
            audio_file_path: Путь к аудио файлу
            
        Returns:
            Результат транскрибации
        """
        try:
            import aiofiles
            
            # Читаем файл
            async with aiofiles.open(audio_file_path, 'rb') as f:
                audio_data = await f.read()
            
            # Отправляем запрос к Whisper API
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}"
                }
                
                data = aiohttp.FormData()
                data.add_field('file', audio_data, filename='audio.ogg', content_type='audio/ogg')
                data.add_field('model', 'whisper-1')
                data.add_field('language', 'ru')  # Указываем русский язык
                
                async with session.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers=headers,
                    data=data
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return {
                            'success': True,
                            'text': result.get('text', '').strip()
                        }
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка Whisper API: {response.status} - {error_text}")
                        return {
                            'success': False,
                            'error': f"Ошибка распознавания речи: {response.status}"
                        }
                        
        except Exception as e:
            logger.error(f"Ошибка транскрибации аудио: {e}")
            return {
                'success': False,
                'error': str(e)
            }
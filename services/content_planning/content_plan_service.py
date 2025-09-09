# Сервис контент-планирования
# Управление контент-планами, генерация через GPT, экспорт в Excel

import json
import logging
import os
import pandas as pd
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from services.ai_service.gpt_client import GPTClient
from services.ai_service.image_generator import ImageGenerator
from core.database.database_manager import DatabaseFacade

logger = logging.getLogger(__name__)

class ContentPlanService:
    """Сервис для работы с контент-планами"""
    
    def __init__(self, gpt_client: GPTClient, db: DatabaseFacade):
        self.gpt_client = gpt_client
        self.db = db
        self.image_generator = ImageGenerator(gpt_client)
        self.content_plans_dir = "storage/content_plans"
        self.generated_photos_dir = "storage/content_plan_photos"
        
        # Создаем директории если их нет
        os.makedirs(self.content_plans_dir, exist_ok=True)
        os.makedirs(self.generated_photos_dir, exist_ok=True)
    
    async def generate_weekly_content_plan(self, user_id: int, selected_days: List[str] = None, additional_info: str = "") -> Dict[str, Any]:
        """
        Генерация недельного контент-плана
        
        Args:
            user_id: ID пользователя
            selected_days: Список выбранных дней недели
            additional_info: Дополнительная информация от пользователя
            
        Returns:
            Сгенерированный контент-план в формате JSON
        """
        try:
            # Получаем базу знаний пользователя
            knowledge_base = self.db.knowledge_bases.get_knowledge_base(user_id)
            knowledge_text = knowledge_base.get('knowledge_text', '') if knowledge_base else ''
            
            # Если дни не указаны, используем все дни недели
            if not selected_days:
                selected_days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
            
            # Генерируем контент-план через GPT
            content_plan_json = await self._generate_content_plan_with_gpt(knowledge_text, selected_days, additional_info)
            
            # Генерируем фото для каждого поста ПЕРЕД сохранением
            await self._generate_photos_for_plan(user_id, f"plan_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}", content_plan_json)
            
            # Сохраняем контент-план с уже сгенерированными фото
            plan_id = await self._save_content_plan(user_id, content_plan_json)
            
            return {
                'success': True,
                'plan_id': plan_id,
                'content_plan': content_plan_json
            }
            
        except Exception as e:
            logger.error(f"Ошибка генерации контент-плана для пользователя {user_id}: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def _generate_content_plan_with_gpt(self, knowledge_base: str, selected_days: List[str], additional_info: str = "") -> Dict[str, Any]:
        """Генерация контент-плана через GPT"""
        
        # Получаем текущую дату и время
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%d.%m.%Y")
        current_time = current_datetime.strftime("%H:%M")
        current_weekday = current_datetime.strftime("%A")
        current_month = current_datetime.strftime("%B")
        
        system_prompt = f"""Ты - эксперт по контент-планированию для ресторанного бизнеса.
Твоя задача - создать детальный недельный контент-план на основе базы знаний о заведении.

ТЕКУЩАЯ ИНФОРМАЦИЯ:
- Дата: {current_date} ({current_weekday})
- Время: {current_time}
- Месяц: {current_month}

ВАЖНО: Учитывай текущую дату и время при создании контент-плана. Создавай актуальный контент, который соответствует текущему сезону и времени года.

ТРЕБОВАНИЯ К ОТВЕТУ:
1. Ответ должен быть ТОЛЬКО в формате JSON
2. Структура JSON должна точно соответствовать примеру ниже
3. Каждый пост должен быть уникальным и релевантным
4. Время публикации должно быть оптимальным для ресторанного бизнеса
5. HTML разметка должна быть корректной для Telegram Bot API
6. Промпты для фото должны быть детальными и визуальными
7. ВАЖНО: НЕ используй теги <br>, <br/>, <br /> - используй только \\n для переносов строк!

СТРУКТУРА JSON:
{{
  "week_start_date": "2024-01-15",
  "posts": [
    {{
      "day_of_week": "Понедельник",
      "date": "2024-01-15",
      "time": "12:00",
      "post_text": "<b>🍽️ Новое блюдо недели!</b>\\n\\nПопробуйте наш авторский <a href='https://example.com'>стейк с трюфелем</a> - нежное мясо с ароматным соусом.\\n\\n📍 Забронируйте столик: +7 (XXX) XXX-XX-XX\\n\\n#ресторан #стейк #трюфель #новоеблюдо",
      "photo_prompt": "Elegant restaurant steak with truffle sauce on white plate, professional food photography, warm lighting, restaurant ambiance",
      "photo_path": ""
    }}
  ]
}}

ПРИНЦИПЫ СОЗДАНИЯ ПОСТОВ:
1. Понедельник - новые блюда/меню (подробное описание, ингредиенты, процесс приготовления)
2. Вторник - атмосфера заведения (интерьер, музыка, обслуживание, эмоции)
3. Среда - акции и скидки (четкие условия, выгоды, срочность)
4. Четверг - отзывы клиентов/истории (реальные истории, эмоции, доверие)
5. Пятница - выходные предложения (специальные блюда, мероприятия, атмосфера)
6. Суббота - события и мероприятия (детали события, что ждет гостей)
7. Воскресенье - итоги недели/благодарности (благодарность клиентам, планы на будущее)

ТРЕБОВАНИЯ К КАЧЕСТВУ ПОСТОВ:
- Каждый пост должен быть логически завершенным
- Включать конкретные детали (время, ингредиенты, особенности)
- Создавать эмоциональную связь с читателем
- Иметь четкий призыв к действию
- Максимум 1024 символа для оптимального восприятия
- Использовать HTML разметку для выделения ключевых моментов

ВРЕМЯ ПУБЛИКАЦИИ:
- Завтрак: 08:00-10:00
- Обед: 12:00-14:00
- Ужин: 18:00-20:00
- Вечер: 20:00-22:00

HTML ТЕГИ ДЛЯ TELEGRAM:
- <b>жирный текст</b>
- <i>курсив</i>
- <a href='URL'>ссылка</a>
- \n - перенос строки (НЕ используй <br> теги!)
- \n\n - двойной перенос для абзацев

ПРОМПТЫ ДЛЯ ФОТО:
- Детальное описание блюда
- Стиль фотографии (профессиональная, домашняя, атмосферная)
- Освещение (естественное, теплое, драматическое)
- Композиция (крупный план, общий план, детали)
- Настроение (аппетитное, уютное, праздничное)"""

        # Формируем дополнительную информацию
        additional_info_text = ""
        if additional_info:
            additional_info_text = f"""

ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ ОТ КЛИЕНТА:
{additional_info}

ВАЖНО: Учти эту информацию при создании контент-плана!"""

        user_prompt = f"""
Создай недельный контент-план для ресторана/кафе.

БАЗА ЗНАНИЙ О ЗАВЕДЕНИИ:
{knowledge_base if knowledge_base else "Информация о заведении не предоставлена"}

ВЫБРАННЫЕ ДНИ ДЛЯ ПОСТОВ:
{', '.join(selected_days)}

ТЕКУЩАЯ ДАТА: {datetime.now().strftime('%Y-%m-%d')}{additional_info_text}

КРИТИЧЕСКИ ВАЖНО:
- НЕ ПРИДУМЫВАЙ информацию, которой нет в базе знаний
- Используй ТОЛЬКО факты из базы знаний о заведении
- Если информации недостаточно, создавай общие посты о ресторанной тематике
- НЕ выдумывай названия блюд, цены, адреса, телефоны
- НЕ создавай несуществующие акции или события

Создай контент-план на следующую неделю, начиная с ближайшего понедельника.
Каждый пост должен быть уникальным, привлекательным и мотивировать к посещению заведения.
Включи оптимальное время публикации для каждого дня.
Создай детальные промпты для генерации фото к каждому посту.

ОТВЕТ ТОЛЬКО В ФОРМАТЕ JSON БЕЗ ДОПОЛНИТЕЛЬНОГО ТЕКСТА!
"""

        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.gpt_client.api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": "gpt-4o",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "max_tokens": 3000,
                    "temperature": 0.7
                }
                
                async with session.post(self.gpt_client.api_url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        content_plan_text = result["choices"][0]["message"]["content"].strip()
                        
                        # Парсим JSON (убираем markdown блоки если есть)
                        try:
                            # Убираем markdown блоки ```json и ```
                            if content_plan_text.startswith('```json'):
                                content_plan_text = content_plan_text[7:]  # убираем ```json
                            if content_plan_text.startswith('```'):
                                content_plan_text = content_plan_text[3:]   # убираем ```
                            if content_plan_text.endswith('```'):
                                content_plan_text = content_plan_text[:-3]  # убираем ```
                            
                            content_plan_text = content_plan_text.strip()
                            content_plan = json.loads(content_plan_text)
                            return content_plan
                        except json.JSONDecodeError as e:
                            logger.error(f"Ошибка парсинга JSON от GPT: {e}")
                            logger.error(f"Ответ GPT: {content_plan_text}")
                            return self._get_fallback_content_plan(selected_days)
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка GPT API при генерации контент-плана: {response.status} - {error_text}")
                        return self._get_fallback_content_plan(selected_days)
                        
        except Exception as e:
            logger.error(f"Ошибка при генерации контент-плана через GPT: {e}")
            return self._get_fallback_content_plan(selected_days)
    
    def _get_fallback_content_plan(self, selected_days: List[str]) -> Dict[str, Any]:
        """Fallback контент-план при ошибке генерации"""
        today = datetime.now()
        current_date = today.strftime("%d.%m.%Y")
        current_month = today.strftime("%B")
        
        # Находим ближайший понедельник
        days_until_monday = (7 - today.weekday()) % 7
        if days_until_monday == 0 and today.weekday() != 0:
            days_until_monday = 7
        monday = today + timedelta(days=days_until_monday)
        
        posts = []
        for i, day in enumerate(selected_days):
            post_date = monday + timedelta(days=i)
            posts.append({
                "day_of_week": day,
                "date": post_date.strftime("%Y-%m-%d"),
                "time": "12:00",
                "post_text": f"<b>🍽️ {day} в {current_month}</b>\n\nПриглашаем вас в наш ресторан! Создано {current_date}\n\n📍 Забронируйте столик\n\n#ресторан #{day.lower()} #{current_month.lower()}",
                "photo_prompt": f"Restaurant food for {day} in {current_month}, professional photography, warm lighting, seasonal atmosphere",
                "photo_path": ""
            })
        
        return {
            "week_start_date": monday.strftime("%Y-%m-%d"),
            "posts": posts
        }
    
    async def _save_content_plan(self, user_id: int, content_plan: Dict[str, Any]) -> str:
        """Сохранение контент-плана в файл"""
        plan_id = f"plan_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        file_path = os.path.join(self.content_plans_dir, f"{plan_id}.json")
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(content_plan, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Контент-план {plan_id} сохранен для пользователя {user_id}")
        
        # Автоматически добавляем посты в очередь
        await self._add_posts_to_queue(user_id, content_plan)
        
        return plan_id
    
    async def _generate_photos_for_plan(self, user_id: int, plan_id: str, content_plan: Dict[str, Any]):
        """Генерация фото для каждого поста в контент-плане"""
        try:
            # Используем генератор изображений для создания фото
            updated_plan = await self.image_generator.generate_images_for_content_plan(content_plan, user_id)
            
            # Обновляем контент-план с путями к изображениям
            content_plan['posts'] = updated_plan['posts']
            
            logger.info(f"Изображения сгенерированы для контент-плана {plan_id}")
            
        except Exception as e:
            logger.error(f"Ошибка генерации изображений для контент-плана {plan_id}: {e}")
            # В случае ошибки оставляем пустые пути
            for post in content_plan.get('posts', []):
                post['photo_path'] = ""
    
    async def _add_posts_to_queue(self, user_id: int, content_plan: Dict[str, Any]):
        """Добавление постов из контент-плана в очередь постов"""
        try:
            for post in content_plan.get('posts', []):
                # Создаем дату и время для поста
                post_date = post.get('date', '')
                post_time = post.get('time', '12:00')
                
                if post_date and post_time:
                    # Объединяем дату и время
                    datetime_str = f"{post_date} {post_time}:00"
                    
                    try:
                        # Создаем запланированный пост
                        post_id = self.db.scheduled_posts.create_scheduled_post(
                            user_id=user_id,
                            scheduled_datetime=datetime_str,
                            post_text=post.get('post_text', ''),
                            photo_path=post.get('photo_path', '')
                        )
                        
                        logger.info(f"Пост {post_id} добавлен в очередь для пользователя {user_id} на {datetime_str}")
                        
                    except Exception as e:
                        logger.error(f"Ошибка добавления поста в очередь: {e}")
                        
        except Exception as e:
            logger.error(f"Ошибка добавления постов из контент-плана в очередь: {e}")
    
    def get_content_plan(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение последнего контент-плана пользователя"""
        try:
            # Ищем последний контент-план пользователя
            plan_files = [f for f in os.listdir(self.content_plans_dir) if f.startswith(f"plan_{user_id}_")]
            if not plan_files:
                return None
            
            # Берем самый новый файл
            latest_plan = sorted(plan_files)[-1]
            plan_path = os.path.join(self.content_plans_dir, latest_plan)
            
            with open(plan_path, 'r', encoding='utf-8') as f:
                content_plan = json.load(f)
            
            return content_plan
            
        except Exception as e:
            logger.error(f"Ошибка получения контент-плана для пользователя {user_id}: {e}")
            return None
    
    def delete_content_plan(self, user_id: int) -> bool:
        """Удаление контент-плана пользователя"""
        try:
            # Удаляем все файлы контент-планов пользователя
            plan_files = [f for f in os.listdir(self.content_plans_dir) if f.startswith(f"plan_{user_id}_")]
            photo_files = [f for f in os.listdir(self.generated_photos_dir) if f.startswith(f"plan_{user_id}_")]
            
            for plan_file in plan_files:
                os.remove(os.path.join(self.content_plans_dir, plan_file))
            
            for photo_file in photo_files:
                os.remove(os.path.join(self.generated_photos_dir, photo_file))
            
            logger.info(f"Контент-план пользователя {user_id} удален")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка удаления контент-плана для пользователя {user_id}: {e}")
            return False
    
    def export_to_excel(self, user_id: int) -> Optional[str]:
        """Экспорт контент-плана в Excel с встроенными изображениями"""
        try:
            content_plan = self.get_content_plan(user_id)
            if not content_plan:
                return None
            
            # Создаем DataFrame
            posts_data = []
            for post in content_plan.get('posts', []):
                posts_data.append({
                    'День недели': post.get('day_of_week', ''),
                    'Дата': post.get('date', ''),
                    'Время': post.get('time', ''),
                    'Текст поста': post.get('post_text', '').replace('<br>', '\n').replace('<b>', '').replace('</b>', ''),
                    'Промпт для фото': post.get('photo_prompt', '')
                })
            
            df = pd.DataFrame(posts_data)
            
            # Сохраняем в Excel
            excel_filename = f"content_plan_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            excel_path = os.path.join(self.content_plans_dir, excel_filename)
            
            # Создаем Excel файл с форматированием
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Контент-план', index=False)
                
                # Получаем рабочую книгу и лист
                workbook = writer.book
                worksheet = writer.sheets['Контент-план']
                
                # Настраиваем ширину колонок
                worksheet.column_dimensions['A'].width = 15  # День недели
                worksheet.column_dimensions['B'].width = 12  # Дата
                worksheet.column_dimensions['C'].width = 8   # Время
                worksheet.column_dimensions['D'].width = 50  # Текст поста
                worksheet.column_dimensions['E'].width = 30  # Промпт для фото
            
            logger.info(f"Контент-план пользователя {user_id} экспортирован в Excel: {excel_path}")
            return excel_path
            
        except Exception as e:
            logger.error(f"Ошибка экспорта контент-плана в Excel для пользователя {user_id}: {e}")
            return None
    
    def should_create_weekly_plan(self, user_id: int) -> bool:
        """Проверка, нужно ли создавать новый недельный контент-план"""
        try:
            content_plan = self.get_content_plan(user_id)
            if not content_plan:
                return True
            
            # Проверяем, создан ли план на текущую неделю
            week_start_date = datetime.strptime(content_plan.get('week_start_date', ''), '%Y-%m-%d')
            today = datetime.now()
            
            # Если план создан на прошлую неделю или раньше, создаем новый
            return (today - week_start_date).days >= 7
            
        except Exception as e:
            logger.error(f"Ошибка проверки необходимости создания контент-плана: {e}")
            return True
    
    def import_from_excel(self, user_id: int, excel_path: str) -> bool:
        """Импорт контент-плана из Excel файла"""
        try:
            # Читаем Excel файл
            df = pd.read_excel(excel_path)
            
            # Проверяем наличие необходимых колонок
            required_columns = ['День недели', 'Дата', 'Время', 'Текст поста', 'Промпт для фото']
            if not all(col in df.columns for col in required_columns):
                logger.error(f"Отсутствуют необходимые колонки в Excel файле: {required_columns}")
                return False
            
            # Конвертируем DataFrame в список постов
            posts = []
            for _, row in df.iterrows():
                post = {
                    'day_of_week': str(row['День недели']).strip(),
                    'date': str(row['Дата']).strip(),
                    'time': str(row['Время']).strip(),
                    'post_text': str(row['Текст поста']).strip(),
                    'photo_prompt': str(row['Промпт для фото']).strip(),
                    'photo_path': ''  # Будет сгенерировано позже
                }
                posts.append(post)
            
            # Создаем контент-план
            content_plan = {
                'user_id': user_id,
                'week_start_date': datetime.now().strftime('%Y-%m-%d'),
                'created_at': datetime.now().isoformat(),
                'posts': posts
            }
            
            # Сохраняем контент-план
            success = self.save_content_plan(user_id, content_plan)
            
            if success:
                logger.info(f"Контент-план пользователя {user_id} импортирован из Excel: {excel_path}")
                return True
            else:
                logger.error(f"Ошибка сохранения импортированного контент-плана для пользователя {user_id}")
                return False
                
        except Exception as e:
            logger.error(f"Ошибка импорта контент-плана из Excel для пользователя {user_id}: {e}")
            return False

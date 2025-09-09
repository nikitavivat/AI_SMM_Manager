# Flask приложение для веб-админки
# Простой интерфейс для управления базой данных

import os
import sys
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import logging
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем корневую директорию в путь
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from services.admin.web_admin import WebAdmin

logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('ADMIN_SECRET_KEY', 'default_secret_key')

# Инициализация админки
admin = WebAdmin()

@app.route('/')
def index():
    """Главная страница - аутентификация"""
    if session.get('authenticated'):
        return redirect(url_for('dashboard'))
    return render_template('admin/login.html')

@app.route('/login', methods=['POST'])
def login():
    """Обработка входа"""
    password = request.form.get('password', '')
    
    if admin.authenticate(password):
        session['authenticated'] = True
        flash('Успешный вход в систему', 'success')
        return redirect(url_for('dashboard'))
    else:
        flash('Неверный пароль', 'error')
        return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """Выход из системы"""
    session.pop('authenticated', None)
    admin.logout()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """Главная панель админки"""
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    
    try:
        tables = admin.get_tables_list()
        return render_template('admin/dashboard.html', tables=tables)
    except Exception as e:
        flash(f'Ошибка загрузки панели: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/table/<table_name>')
def table_view(table_name):
    """Просмотр таблицы"""
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    
    try:
        page = int(request.args.get('page', 1))
        limit = 50
        offset = (page - 1) * limit
        
        table_data = admin.get_table_data(table_name, limit, offset)
        
        # Вычисляем пагинацию
        total_pages = (table_data['total'] + limit - 1) // limit
        
        return render_template('admin/table_view.html', 
                             table_name=table_name,
                             table_data=table_data,
                             current_page=page,
                             total_pages=total_pages)
    except Exception as e:
        flash(f'Ошибка загрузки таблицы: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/table/<table_name>/create', methods=['GET', 'POST'])
def create_record(table_name):
    """Создание записи"""
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    
    try:
        if request.method == 'POST':
            # Получаем данные из формы
            form_data = {}
            for key, value in request.form.items():
                if key.startswith('field_'):
                    field_name = key[6:]  # убираем 'field_'
                    form_data[field_name] = value
            
            # Обработка checkbox полей (boolean)
            for key, value in request.form.items():
                if key.startswith('field_'):
                    field_name = key[6:]
                    if field_name not in form_data:  # checkbox не отмечен
                        form_data[field_name] = 'false'
            
            # Создаем запись
            record_id = admin.create_record(table_name, form_data)
            flash(f'Запись создана с ID: {record_id}', 'success')
            return redirect(url_for('table_view', table_name=table_name))
        
        # GET запрос - показываем форму
        table_data = admin.get_table_data(table_name, 1, 0)
        schema = table_data['schema']
        
        # Получаем опции для внешних ключей
        foreign_options = {}
        for field_name, field_schema in schema['fields'].items():
            if 'foreign_key' in field_schema:
                foreign_options[field_name] = admin.get_foreign_key_options(table_name, field_name)
        
        return render_template('admin/create_record.html',
                             table_name=table_name,
                             schema=schema,
                             foreign_options=foreign_options)
    except Exception as e:
        flash(f'Ошибка создания записи: {str(e)}', 'error')
        return redirect(url_for('table_view', table_name=table_name))

@app.route('/table/<table_name>/edit/<int:record_id>', methods=['GET', 'POST'])
def edit_record(table_name, record_id):
    """Редактирование записи"""
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    
    try:
        if request.method == 'POST':
            # Получаем данные из формы
            form_data = {}
            for key, value in request.form.items():
                if key.startswith('field_'):
                    field_name = key[6:]  # убираем 'field_'
                    form_data[field_name] = value
            
            # Обработка checkbox полей (boolean)
            for key, value in request.form.items():
                if key.startswith('field_'):
                    field_name = key[6:]
                    if field_name not in form_data:  # checkbox не отмечен
                        form_data[field_name] = 'false'
            
            # Обновляем запись
            admin.update_record(table_name, record_id, form_data)
            flash('Запись обновлена', 'success')
            return redirect(url_for('table_view', table_name=table_name))
        
        # GET запрос - показываем форму
        record = admin.get_record(table_name, record_id)
        table_data = admin.get_table_data(table_name, 1, 0)
        schema = table_data['schema']
        
        # Получаем опции для внешних ключей
        foreign_options = {}
        for field_name, field_schema in schema['fields'].items():
            if 'foreign_key' in field_schema:
                foreign_options[field_name] = admin.get_foreign_key_options(table_name, field_name)
        
        return render_template('admin/edit_record.html',
                             table_name=table_name,
                             record_id=record_id,
                             record=record,
                             schema=schema,
                             foreign_options=foreign_options)
    except Exception as e:
        flash(f'Ошибка редактирования записи: {str(e)}', 'error')
        return redirect(url_for('table_view', table_name=table_name))

@app.route('/table/<table_name>/delete/<int:record_id>', methods=['POST'])
def delete_record(table_name, record_id):
    """Удаление записи"""
    if not session.get('authenticated'):
        return redirect(url_for('index'))
    
    try:
        admin.delete_record(table_name, record_id)
        flash('Запись удалена', 'success')
    except Exception as e:
        flash(f'Ошибка удаления записи: {str(e)}', 'error')
    
    return redirect(url_for('table_view', table_name=table_name))

@app.route('/api/table/<table_name>/data')
def api_table_data(table_name):
    """API для получения данных таблицы"""
    if not session.get('authenticated'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 50))
        offset = (page - 1) * limit
        
        table_data = admin.get_table_data(table_name, limit, offset)
        return jsonify(table_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    """Обработка 404 ошибки"""
    return render_template('admin/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Обработка 500 ошибки"""
    return render_template('admin/500.html'), 500

def run_admin(host='127.0.0.1', port=5000, debug=False):
    """Запуск админки"""
    try:
        print(f"Запуск админки на http://{host}:{port}")
        print(f"Пароль: {admin.ADMIN_PASSWORD}")
        app.run(host=host, port=port, debug=debug)
    except Exception as e:
        logger.error(f"Ошибка запуска админки: {e}")
        raise
    finally:
        admin.close()

if __name__ == '__main__':
    run_admin(debug=True)

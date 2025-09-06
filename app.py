from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import string
import random
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# Конфигурация базы данных
DATABASE = 'url_shortener.db'

def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT NOT NULL,
            short_code TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            click_count INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def generate_short_code(length=6):
    """Генерация короткого кода для ссылки"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def is_valid_url(url):
    """Простая проверка валидности URL"""
    return url.startswith(('http://', 'https://'))

@app.route('/')
def index():
    """Главная страница с формой"""
    return render_template('index.html')

@app.route('/shorten', methods=['POST'])
def shorten_url():
    """API для укорачивания ссылки"""
    data = request.get_json()
    original_url = data.get('url', '').strip()
    
    if not original_url:
        return jsonify({'error': 'URL не может быть пустым'}), 400
    
    if not is_valid_url(original_url):
        return jsonify({'error': 'Неверный формат URL'}), 400
    
    # Проверяем, не существует ли уже такая ссылка
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT short_code FROM urls WHERE original_url = ?', (original_url,))
    existing = cursor.fetchone()
    
    if existing:
        conn.close()
        return jsonify({
            'short_url': request.host_url + existing[0],
            'original_url': original_url
        })
    
    # Генерируем новый короткий код
    while True:
        short_code = generate_short_code()
        cursor.execute('SELECT id FROM urls WHERE short_code = ?', (short_code,))
        if not cursor.fetchone():
            break
    
    # Сохраняем в базу данных
    expires_at = datetime.now() + timedelta(days=30)  # Ссылка действительна 30 дней
    cursor.execute('''
        INSERT INTO urls (original_url, short_code, expires_at)
        VALUES (?, ?, ?)
    ''', (original_url, short_code, expires_at))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'short_url': request.host_url + short_code,
        'original_url': original_url
    })

@app.route('/<short_code>')
def redirect_to_original(short_code):
    """Редирект на оригинальную ссылку"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT original_url, expires_at FROM urls 
        WHERE short_code = ? AND (expires_at IS NULL OR expires_at > ?)
    ''', (short_code, datetime.now()))
    
    result = cursor.fetchone()
    
    if result:
        # Увеличиваем счетчик кликов
        cursor.execute('UPDATE urls SET click_count = click_count + 1 WHERE short_code = ?', (short_code,))
        conn.commit()
        conn.close()
        return redirect(result[0])
    else:
        conn.close()
        return render_template('404.html'), 404

@app.route('/stats/<short_code>')
def get_stats(short_code):
    """Получение статистики по короткой ссылке"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT original_url, click_count, created_at, expires_at 
        FROM urls WHERE short_code = ?
    ''', (short_code,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return jsonify({
            'original_url': result[0],
            'click_count': result[1],
            'created_at': result[2],
            'expires_at': result[3]
        })
    else:
        return jsonify({'error': 'Ссылка не найдена'}), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=8080)

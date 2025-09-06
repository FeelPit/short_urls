# 🔗 Сервис-укорачиватель ссылок

Простой и эффективный сервис для укорачивания длинных URL-адресов, созданный для экономии на SMS-сообщениях.

## 🚀 Возможности

- **Укорачивание ссылок** - преобразование длинных URL в короткие коды
- **Автоматическое истечение** - ссылки действительны 30 дней
- **Статистика переходов** - отслеживание количества кликов
- **Современный интерфейс** - минималистичный и удобный веб-интерфейс
- **API** - RESTful API для интеграции с другими сервисами

## 📦 Установка

1. Клонируйте репозиторий:
```bash
git clone https://github.com/FeelPit/short_urls
cd test_cto
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Запустите приложение:
```bash
python app.py
```

4. Откройте браузер и перейдите по адресу: `http://localhost:8080`

## 🛠 Использование

### Веб-интерфейс
- Откройте главную страницу
- Вставьте длинную ссылку в поле ввода
- Нажмите "Укоротить ссылку"
- Скопируйте полученную короткую ссылку

### API

#### Укорачивание ссылки
```bash
POST /shorten
Content-Type: application/json

{
    "url": "https://example.com/very-long-url"
}
```

Ответ:
```json
{
    "short_url": "http://localhost:8080/abc123",
    "original_url": "https://example.com/very-long-url"
}
```

#### Получение статистики
```bash
GET /stats/{short_code}
```

Ответ:
```json
{
    "original_url": "https://example.com/very-long-url",
    "click_count": 42,
    "created_at": "2024-01-01 12:00:00",
    "expires_at": "2024-01-31 12:00:00"
}
```

## 🗄 База данных

Сервис использует SQLite для хранения данных. База данных создается автоматически при первом запуске.

Структура таблицы `urls`:
- `id` - уникальный идентификатор
- `original_url` - оригинальная ссылка
- `short_code` - короткий код (6 символов)
- `created_at` - дата создания
- `expires_at` - дата истечения
- `click_count` - количество переходов

## 🔧 Технические детали

- **Backend**: Flask (Python)
- **База данных**: SQLite
- **Frontend**: HTML, CSS, JavaScript (vanilla)
- **Алгоритм генерации**: случайные символы (буквы + цифры)
- **Длина короткого кода**: 6 символов
- **Время жизни ссылки**: 30 дней

## 📊 Примеры использования

### Экономия на SMS
- **До**: `https://tracking.example.com/campaign/12345/user/67890/utm_source=sms&utm_medium=push&utm_campaign=winter_sale` (120 символов)
- **После**: `http://localhost:8080/abc123` (28 символов)
- **Экономия**: 92 символа = 1 SMS вместо 2

### Интеграция с CRM
```python
import requests

# Укорачивание ссылки через API
response = requests.post('http://localhost:8080/shorten', 
                        json={'url': 'https://example.com/tracking-link'})
short_url = response.json()['short_url']

# Отправка SMS с короткой ссылкой
send_sms(f"Ваш заказ готов! Отследить: {short_url}")
```

## 🚀 Развертывание

Для продакшена рекомендуется:
1. Использовать PostgreSQL вместо SQLite
2. Настроить Nginx как reverse proxy
3. Использовать Gunicorn для запуска Flask
4. Настроить HTTPS
5. Добавить мониторинг и логирование

## 📝 Лицензия

MIT License

# China Together Delivery System - Архитектура

## 📋 Содержание

1. [Обзор системы](#обзор-системы)
2. [Архитектура высокого уровня](#архитектура-высокого-уровня)
3. [Компоненты системы](#компоненты-системы)
4. [Структура базы данных](#структура-базы-данных)
5. [API и интеграции](#api-и-интеграции)
6. [Безопасность](#безопасность)
7. [Развертывание](#развертывание)
8. [Мониторинг и логирование](#мониторинг-и-логирование)
9. [Масштабирование](#масштабирование)

---

## Обзор системы

### Назначение

China Together Delivery System - это комплексная платформа для управления доставками товаров из Китая, включающая:
- Калькулятор стоимости доставки
- Telegram бот для автоматизации коммуникации
- Систему управления заказами
- Аналитическую панель для менеджеров и директора

### Бизнес-процессы

```
┌─────────────┐
│   Клиент    │
└──────┬──────┘
       │
       ├─→ Telegram Bot ─→ Расчет стоимости
       ├─→ Web Interface ─→ Заполнение заявки
       └─→ Google Forms ──→ Формальная заявка
                │
                ▼
       ┌────────────────┐
       │  База данных   │
       └────────┬───────┘
                │
                ▼
       ┌────────────────┐
       │  Менеджер      │ ← Order Manager
       └────────┬───────┘
                │
                ├─→ Обработка заявки
                ├─→ Отслеживание статуса
                └─→ Формирование отчетов
                         │
                         ▼
                ┌────────────────┐
                │   Директор     │ ← Analytics
                └────────────────┘
```

---

## Архитектура высокого уровня

### Ветка `main` - Delivery Calculator

**Назначение**: Калькулятор доставки с Telegram ботом и базовым веб-интерфейсом

```
┌──────────────────────────────────────────────────────┐
│                   Main Branch                         │
├──────────────────────────────────────────────────────┤
│                                                       │
│  ┌─────────────┐    ┌──────────────┐                │
│  │  Telegram   │    │  Flask API   │                │
│  │     Bot     │◄───┤  (api.py)    │                │
│  │  (bot.py)   │    │              │                │
│  └─────────────┘    └──────┬───────┘                │
│                            │                         │
│  ┌─────────────┐    ┌──────▼───────┐                │
│  │  Web UI     │◄───┤  Web App     │                │
│  │  (Templates)│    │  (app.py)    │                │
│  └─────────────┘    └──────┬───────┘                │
│                            │                         │
│  ┌─────────────┐    ┌──────▼───────┐                │
│  │   Google    │◄───┤   Services   │                │
│  │    Forms    │    │ (order.py)   │                │
│  └─────────────┘    └──────┬───────┘                │
│                            │                         │
│                     ┌──────▼───────┐                │
│                     │  PostgreSQL  │                │
│                     │   Database   │                │
│                     └──────────────┘                │
└──────────────────────────────────────────────────────┘
```

### Ветка `order-manager` - Order Management System

**Назначение**: Полнофункциональная система управления заказами для менеджеров

```
┌──────────────────────────────────────────────────────┐
│              Order Manager Branch                     │
├──────────────────────────────────────────────────────┤
│                                                       │
│  ┌─────────────────────────────────────┐            │
│  │         Web Interface                │            │
│  │  ┌─────────┬────────┬──────────┐    │            │
│  │  │  Login  │ Orders │Analytics │    │            │
│  │  └────┬────┴───┬────┴─────┬────┘    │            │
│  └───────┼────────┼──────────┼─────────┘            │
│          │        │          │                       │
│  ┌───────▼────────▼──────────▼─────────┐            │
│  │           Auth Layer                 │            │
│  │    (Sessions, Roles, Permissions)    │            │
│  └───────┬────────┬──────────┬─────────┘            │
│          │        │          │                       │
│  ┌───────▼───┐ ┌──▼────┐ ┌──▼─────────┐            │
│  │  Orders   │ │ Users │ │ Analytics  │            │
│  │  Service  │ │Service│ │  Service   │            │
│  └─────┬─────┘ └───┬───┘ └──────┬─────┘            │
│        │           │            │                   │
│        └───────────┴────────────┘                   │
│                    │                                 │
│             ┌──────▼───────┐                        │
│             │  PostgreSQL  │                        │
│             │   Database   │                        │
│             └──────────────┘                        │
└──────────────────────────────────────────────────────┘
```

---

## Компоненты системы

### Ветка `main` - Delivery Calculator

#### 1. Telegram Bot (`bot.py`)

**Функции:**
- Прием запросов от пользователей
- Расчет стоимости доставки
- Сохранение данных в БД
- Отправка уведомлений

**Технологии:**
- `aiogram 3.3.0` - асинхронный фреймворк для Telegram Bot API
- `aiohttp` - асинхронные HTTP запросы

**Архитектура:**
```python
# Структура бота
TelegramBot
├── Handlers (обработчики команд)
│   ├── /start - приветствие
│   ├── /calculate - калькулятор
│   └── /order - оформление заказа
├── Middleware (промежуточное ПО)
│   ├── Logging
│   └── Rate limiting
└── States (состояния FSM)
    ├── CalculatorState
    └── OrderState
```

#### 2. Web API (`api.py`)

**Endpoints:**
```
GET  /api/calculate       - Расчет стоимости доставки
POST /api/order           - Создание заказа
GET  /api/rates           - Получение курсов валют
GET  /api/tariffs         - Получение тарифов
```

**Ответственность:**
- REST API для внешних интеграций
- Валидация входных данных
- Расчет стоимости на основе тарифов
- Работа с курсами валют

#### 3. Web Application (`app.py`)

**Функции:**
- Отображение веб-интерфейса
- Загрузка Excel файлов с тарифами
- Генерация PDF с тарифами
- Дашборд заказов

**Маршруты:**
```python
GET  /                    - Главная страница
GET  /dashboard          - Панель управления
GET  /orders             - Список заказов
POST /upload             - Загрузка файлов
GET  /tariffs/pdf        - Скачать PDF тарифов
```

#### 4. Order Service (`order.py`)

**Функции:**
- Создание заявок на выкуп
- Интеграция с Google Forms
- Отправка уведомлений
- Управление статусами заказов

**Схема работы:**
```
User Input → Validation → DB Save → Google Form → Telegram Notification
```

#### 5. Notification Service (`notification_sender.py`, `telegram_notifier.py`)

**Функции:**
- Отправка уведомлений менеджерам
- Логирование отправленных сообщений
- Обработка ошибок отправки

#### 6. PDF Generation (`pdf_generator.py`)

**Функции:**
- Генерация PDF с тарифами из Excel
- Кэширование сгенерированных файлов
- Информация о последнем обновлении

---

### Ветка `order-manager` - Order Management System

#### 1. Модуль авторизации

**Компоненты:**
```python
Auth Module
├── User Model
│   ├── id (PRIMARY KEY)
│   ├── email (UNIQUE)
│   ├── password_hash (bcrypt)
│   ├── role (director/manager)
│   └── permissions (JSON)
├── Session Management
│   ├── Flask Sessions
│   ├── Secret Key Management
│   └── Session Timeout
└── Decorators
    ├── @require_auth
    ├── @require_role(role)
    └── @require_permission(perm)
```

**Роли и права:**
```
Director (Директор)
├── Полный доступ ко всем функциям
├── Управление пользователями
├── Доступ к аналитике
└── Настройка системы

Manager (Менеджер)
├── Просмотр заказов
├── Изменение статусов заказов
├── Работа с клиентами
└── Базовая аналитика (свои заказы)
```

#### 2. Модуль управления заказами

**Статусы заказа:**
```
new → in_progress → delivery_calculated → in_transit → delivered
  │                                                         │
  └─────────────────→ cancelled ←──────────────────────────┘
```

**Операции:**
- Создание заказа
- Назначение менеджера
- Изменение статуса с комментарием
- История изменений
- Экспорт в Excel/PDF

#### 3. Модуль аналитики

**Метрики для директора:**
```python
Analytics Dashboard
├── Conversion Funnel
│   ├── Всего пользователей
│   ├── Выполнивших расчеты
│   ├── Оформивших заказы
│   └── Конверсия (%)
├── Manager Performance
│   ├── Количество заказов
│   ├── Среднее время обработки
│   ├── Процент завершенных
│   └── Рейтинг менеджеров
├── Financial Metrics
│   ├── Общий объем заказов (CNY)
│   ├── Средняя стоимость заказа
│   ├── Тренд по месяцам
│   └── Прогноз выручки
└── Operational Metrics
    ├── Активные заказы
    ├── Среднее время доставки
    ├── Загрузка менеджеров
    └── System Health
```

#### 4. Модуль управления клиентами

**Функции:**
- База данных клиентов
- История заказов клиента
- Контактная информация
- Расчеты для клиента
- Генерация счетов

#### 5. Модуль настроек

**Функции:**
- Управление курсом валют
- Загрузка Excel с тарифами
- Генерация PDF
- Резервное копирование
- Мониторинг системы

---

## Структура базы данных

### Схема `delivery_test`

#### Таблица `telegram_users`
```sql
CREATE TABLE delivery_test.telegram_users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(255),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    phone_number VARCHAR(50),
    email VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_active TIMESTAMP WITH TIME ZONE,
    is_blocked BOOLEAN DEFAULT FALSE
);
```

#### Таблица `user_calculation`
```sql
CREATE TABLE delivery_test.user_calculation (
    id SERIAL PRIMARY KEY,
    telegram_user_id INTEGER REFERENCES delivery_test.telegram_users(id),
    weight DECIMAL(10,2),
    volume DECIMAL(10,3),
    delivery_type VARCHAR(50),
    total_cost_cny DECIMAL(10,2),
    total_cost_usd DECIMAL(10,2),
    exchange_rate DECIMAL(10,6),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Таблица `purchase_requests`
```sql
CREATE TABLE delivery_test.purchase_requests (
    id SERIAL PRIMARY KEY,
    telegram_user_id INTEGER REFERENCES delivery_test.telegram_users(id),
    calculation_id INTEGER REFERENCES delivery_test.user_calculation(id),
    email VARCHAR(255) NOT NULL,
    telegram_contact VARCHAR(255) NOT NULL,
    supplier_link TEXT,
    order_amount VARCHAR(100),
    promo_code VARCHAR(100),
    additional_notes TEXT,
    terms_accepted BOOLEAN DEFAULT FALSE,
    status VARCHAR(50) DEFAULT 'new',
    assigned_manager_email VARCHAR(255),
    manager_notes TEXT,
    google_form_submitted BOOLEAN DEFAULT FALSE,
    google_form_submission_time TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Таблица `order_status_history`
```sql
CREATE TABLE delivery_test.order_status_history (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES delivery_test.purchase_requests(id),
    old_status VARCHAR(50),
    new_status VARCHAR(50),
    changed_by VARCHAR(255),
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Таблица `exchange_rates`
```sql
CREATE TABLE delivery_test.exchange_rates (
    id SERIAL PRIMARY KEY,
    currency_pair VARCHAR(10) NOT NULL,
    rate DECIMAL(10,6) NOT NULL,
    source VARCHAR(50),
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Таблица `system_users` (order-manager)
```sql
CREATE TABLE delivery_test.system_users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255),
    full_name VARCHAR(255),
    role VARCHAR(50) NOT NULL,
    permissions JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);
```

#### Таблица `manager_actions` (order-manager)
```sql
CREATE TABLE delivery_test.manager_actions (
    id SERIAL PRIMARY KEY,
    manager_email VARCHAR(255) NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    target_id INTEGER,
    target_type VARCHAR(50),
    description TEXT,
    details JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Индексы

```sql
-- Для производительности
CREATE INDEX idx_telegram_users_telegram_id ON delivery_test.telegram_users(telegram_id);
CREATE INDEX idx_user_calculation_user_id ON delivery_test.user_calculation(telegram_user_id);
CREATE INDEX idx_purchase_requests_user_id ON delivery_test.purchase_requests(telegram_user_id);
CREATE INDEX idx_purchase_requests_status ON delivery_test.purchase_requests(status);
CREATE INDEX idx_purchase_requests_created_at ON delivery_test.purchase_requests(created_at);
CREATE INDEX idx_order_status_history_order_id ON delivery_test.order_status_history(order_id);
CREATE INDEX idx_manager_actions_email ON delivery_test.manager_actions(manager_email);
CREATE INDEX idx_manager_actions_created_at ON delivery_test.manager_actions(created_at);
```

---

## API и интеграции

### Внешние интеграции

#### 1. Telegram Bot API
```python
# Webhook или Long Polling
# URL: https://api.telegram.org/bot{TOKEN}/
# Методы:
# - sendMessage
# - sendDocument
# - answerCallbackQuery
```

#### 2. Google Forms API
```python
# Автоматическая отправка заявок
# URL формы: настраивается через admin
# Поля: извлекаются через extract_google_form_fields.py
```

### Internal API

#### REST API Endpoints (main)

```
Calculation API
├── POST /api/calculate
│   Request: {
│       "weight": float,
│       "volume": float,
│       "delivery_type": string
│   }
│   Response: {
│       "cost_cny": float,
│       "cost_usd": float,
│       "exchange_rate": float
│   }
│
Order API
├── POST /api/order
│   Request: {
│       "email": string,
│       "telegram": string,
│       "supplier_link": string,
│       "amount": string,
│       "notes": string
│   }
│   Response: {
│       "order_id": integer,
│       "status": string
│   }
│
Rates API
└── GET /api/rates
    Response: {
        "CNY/USD": float,
        "updated_at": timestamp
    }
```

#### REST API Endpoints (order-manager)

```
Auth API
├── POST /login
│   Request: { "email": string }
│   Response: { "success": bool, "role": string }
├── GET /logout
│   Response: { "success": bool }
│
Orders API
├── GET /api/orders
│   Query: ?status=&manager=&date_from=&date_to=
│   Response: [ { order_object }, ... ]
├── POST /api/orders/{id}/status
│   Request: { "status": string, "comment": string }
│   Response: { "success": bool }
├── POST /api/orders/{id}/assign
│   Request: { "manager_email": string }
│   Response: { "success": bool }
├── GET /api/export/orders
│   Response: Excel file
│
Users API
├── GET /api/users
│   Response: [ { user_object }, ... ]
├── GET /api/users/{id}
│   Response: { user_object }
├── POST /api/users/{id}/calculate
│   Request: { calculation_params }
│   Response: { cost_cny, cost_usd }
│
Analytics API
├── GET /api/analytics/funnel
│   Response: { conversion_data }
├── GET /api/analytics/managers
│   Response: [ { manager_stats }, ... ]
├── GET /api/analytics/financial
│   Query: ?period=month|quarter|year
│   Response: { financial_metrics }
│
Settings API
├── POST /api/exchange-rate
│   Request: { "rate": float, "source": string }
│   Response: { "success": bool }
├── POST /api/upload/excel
│   Request: multipart/form-data
│   Response: { "success": bool, "rows": int }
└── GET /api/system/health
    Response: {
        "database": bool,
        "disk_space": float,
        "memory": float
    }
```

---

## Безопасность

### Уровни безопасности

#### 1. Инфраструктурный уровень

**Требования:**
- HTTPS обязателен для production
- Firewall настроен на порты 80, 443, 5432
- SSH доступ только по ключу
- Регулярные обновления ОС

**Конфигурация nginx:**
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://127.0.0.1:8060;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### 2. Уровень приложения

**Аутентификация:**
```python
# order-manager использует Flask Sessions
# Пароли хэшируются через bcrypt

import bcrypt

def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')

def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(
        password.encode('utf-8'),
        hashed.encode('utf-8')
    )
```

**Управление сессиями:**
```python
# Безопасный SECRET_KEY
app.secret_key = os.getenv('SECRET_KEY')  # 64 символа

# Конфигурация сессий
app.config.update(
    SESSION_COOKIE_SECURE=True,        # Только HTTPS
    SESSION_COOKIE_HTTPONLY=True,      # Недоступно для JS
    SESSION_COOKIE_SAMESITE='Lax',     # CSRF защита
    PERMANENT_SESSION_LIFETIME=28800   # 8 часов
)
```

**CSRF Protection:**
```python
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)
```

#### 3. Уровень данных

**SQL Injection Protection:**
```python
# ✅ Правильно - параметризованные запросы
cursor.execute(
    "SELECT * FROM users WHERE email = %s",
    (email,)
)

# ❌ Неправильно - конкатенация строк
cursor.execute(
    f"SELECT * FROM users WHERE email = '{email}'"
)
```

**Валидация входных данных:**
```python
from marshmallow import Schema, fields, validate

class OrderSchema(Schema):
    email = fields.Email(required=True)
    telegram = fields.Str(
        required=True,
        validate=validate.Regexp(r'^@?[a-zA-Z0-9_]{5,32}$')
    )
    supplier_link = fields.Url(required=True)
    amount = fields.Decimal(required=True, validate=validate.Range(min=0))
```

**Шифрование чувствительных данных:**
```python
from cryptography.fernet import Fernet

# Для хранения токенов и API ключей
def encrypt_data(data: str, key: bytes) -> str:
    f = Fernet(key)
    return f.encrypt(data.encode()).decode()

def decrypt_data(encrypted: str, key: bytes) -> str:
    f = Fernet(key)
    return f.decrypt(encrypted.encode()).decode()
```

#### 4. Защита от атак

**Rate Limiting:**
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route("/api/calculate")
@limiter.limit("10 per minute")
def calculate():
    pass
```

**XSS Protection:**
```python
# Автоматическое экранирование в Jinja2
# Дополнительно:
from markupsafe import escape

@app.route("/search")
def search():
    query = escape(request.args.get('q', ''))
    return render_template('search.html', query=query)
```

**File Upload Security:**
```python
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'pdf'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400

    file = request.files['file']
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400

    # Сканирование на вирусы (опционально)
    # scan_file(file)

    # Безопасное имя файла
    from werkzeug.utils import secure_filename
    filename = secure_filename(file.filename)

    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return jsonify({'success': True})
```

#### 5. Логирование действий

**Аудит безопасности:**
```python
def log_security_event(event_type: str, details: dict):
    """Логирование событий безопасности"""
    logger.warning(f"SECURITY: {event_type}", extra={
        'event': event_type,
        'user': session.get('user_email'),
        'ip': request.remote_addr,
        'timestamp': datetime.now(MOSCOW_TZ).isoformat(),
        'details': details
    })

# Примеры использования
log_security_event('failed_login', {'email': email})
log_security_event('unauthorized_access', {'endpoint': request.endpoint})
log_security_event('suspicious_activity', {'action': 'multiple_failed_attempts'})
```

### Переменные окружения

**Обязательные переменные:**
```bash
# .env файл - НИКОГДА НЕ КОММИТИТЬ!

# База данных
DB_NAME=delivery_db
DB_USER=your_user
DB_PASSWORD=strong_password_here
DB_HOST=localhost
DB_PORT=5432

# Безопасность
SECRET_KEY=64_character_random_string_generated_by_secrets_module
ENCRYPTION_KEY=fernet_key_for_sensitive_data

# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Google
GOOGLE_FORM_URL=your_form_url

# Окружение
FLASK_ENV=production
DEBUG=False
```

---

## Развертывание

### Подготовка сервера

```bash
# 1. Обновление системы
sudo apt update && sudo apt upgrade -y

# 2. Установка зависимостей
sudo apt install -y python3.11 python3-pip python3-venv postgresql nginx

# 3. Установка PostgreSQL
sudo -u postgres psql
CREATE DATABASE delivery_db;
CREATE USER delivery_user WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON DATABASE delivery_db TO delivery_user;
\q

# 4. Настройка Firewall
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

### Развертывание ветки `main`

```bash
# 1. Клонирование репозитория
cd /var/www
sudo git clone https://github.com/your/repo.git delivery-calculator
cd delivery-calculator
git checkout main

# 2. Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# 3. Установка зависимостей
pip install -r requirements.txt

# 4. Настройка переменных окружения
cp .env.example .env
nano .env  # Заполнить реальные значения

# 5. Инициализация БД
python -c "from src.database.init_db import init_all_tables; init_all_tables()"

# 6. Создание systemd сервисов
# API Service
sudo nano /etc/systemd/system/delivery-api.service

# Bot Service
sudo nano /etc/systemd/system/delivery-bot.service

# 7. Запуск сервисов
sudo systemctl enable delivery-api
sudo systemctl enable delivery-bot
sudo systemctl start delivery-api
sudo systemctl start delivery-bot

# 8. Настройка nginx
sudo nano /etc/nginx/sites-available/delivery-calculator
sudo ln -s /etc/nginx/sites-available/delivery-calculator /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Развертывание ветки `order-manager`

```bash
# Аналогично main, но:
cd /var/www/order-manager
git checkout order-manager

# Systemd service
sudo nano /etc/systemd/system/order-manager.service
```

### Systemd Service Files

**delivery-api.service:**
```ini
[Unit]
Description=China Together Delivery API
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/delivery-calculator
Environment="PATH=/var/www/delivery-calculator/venv/bin"
ExecStart=/var/www/delivery-calculator/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:8060 \
    --timeout 120 \
    --access-logfile /var/log/delivery-calculator/access.log \
    --error-logfile /var/log/delivery-calculator/error.log \
    app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

**delivery-bot.service:**
```ini
[Unit]
Description=China Together Telegram Bot
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/delivery-calculator
Environment="PATH=/var/www/delivery-calculator/venv/bin"
ExecStart=/var/www/delivery-calculator/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Docker Deployment

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: delivery_db
      POSTGRES_USER: delivery_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - delivery_network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U delivery_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8060:8060"
    environment:
      - DB_HOST=db
      - DB_NAME=delivery_db
      - DB_USER=delivery_user
      - DB_PASSWORD=${DB_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    networks:
      - delivery_network
    volumes:
      - ./logs:/app/logs
      - ./uploads:/app/uploads
    restart: unless-stopped

  bot:
    build:
      context: .
      dockerfile: Dockerfile.bot
    environment:
      - DB_HOST=db
      - DB_NAME=delivery_db
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
    depends_on:
      db:
        condition: service_healthy
    networks:
      - delivery_network
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
    networks:
      - delivery_network
    restart: unless-stopped

networks:
  delivery_network:
    driver: bridge

volumes:
  postgres_data:
```

---

## Мониторинг и логирование

### Структура логов

```
logs/
├── app.log              # Общие логи приложения
├── api.log              # API запросы
├── bot.log              # Telegram бот
├── security.log         # События безопасности
├── database.log         # Запросы к БД
└── errors.log           # Только ошибки
```

### Конфигурация логирования

```python
# src/utils/logging.py
import logging
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import os

def setup_logging(app):
    """Настройка системы логирования"""

    if not os.path.exists('logs'):
        os.makedirs('logs')

    # Формат логов
    formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s '
        '[in %(pathname)s:%(lineno)d]'
    )

    # Основной лог
    file_handler = RotatingFileHandler(
        'logs/app.log',
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    # Лог ошибок
    error_handler = RotatingFileHandler(
        'logs/errors.log',
        maxBytes=10485760,
        backupCount=10
    )
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)

    # Лог безопасности
    security_handler = TimedRotatingFileHandler(
        'logs/security.log',
        when='midnight',
        interval=1,
        backupCount=90
    )
    security_handler.setFormatter(formatter)
    security_handler.setLevel(logging.WARNING)

    # Консольный вывод
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.DEBUG if app.debug else logging.INFO)

    # Применение хендлеров
    app.logger.addHandler(file_handler)
    app.logger.addHandler(error_handler)
    app.logger.addHandler(console_handler)

    # Безопасность в отдельный логгер
    security_logger = logging.getLogger('security')
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.WARNING)

    app.logger.setLevel(logging.INFO)
    app.logger.info('Logging system initialized')
```

### Мониторинг с Prometheus

```python
from prometheus_client import Counter, Histogram, Gauge
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

# Метрики
REQUEST_COUNT = Counter(
    'app_requests_total',
    'Total requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'app_request_latency_seconds',
    'Request latency',
    ['endpoint']
)

ACTIVE_USERS = Gauge(
    'app_active_users',
    'Number of active users'
)

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}
```

### Health Check Endpoint

```python
@app.route('/health')
def health_check():
    """Проверка состояния сервиса"""
    health = {
        'status': 'healthy',
        'timestamp': datetime.now(MOSCOW_TZ).isoformat(),
        'checks': {}
    }

    # Проверка БД
    try:
        conn = connect_to_db()
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        cursor.close()
        conn.close()
        health['checks']['database'] = 'ok'
    except Exception as e:
        health['checks']['database'] = f'error: {str(e)}'
        health['status'] = 'unhealthy'

    # Проверка дискового пространства
    import psutil
    disk = psutil.disk_usage('/')
    health['checks']['disk'] = {
        'total': disk.total,
        'used': disk.used,
        'free': disk.free,
        'percent': disk.percent
    }
    if disk.percent > 90:
        health['status'] = 'degraded'

    # Проверка памяти
    memory = psutil.virtual_memory()
    health['checks']['memory'] = {
        'total': memory.total,
        'available': memory.available,
        'percent': memory.percent
    }
    if memory.percent > 90:
        health['status'] = 'degraded'

    status_code = 200 if health['status'] == 'healthy' else 503
    return jsonify(health), status_code
```

---

## Масштабирование

### Горизонтальное масштабирование

**Load Balancer (nginx):**
```nginx
upstream delivery_api {
    least_conn;
    server 10.0.1.10:8060 weight=3;
    server 10.0.1.11:8060 weight=2;
    server 10.0.1.12:8060 weight=1;
    server 10.0.1.13:8060 backup;
}

server {
    listen 80;
    location / {
        proxy_pass http://delivery_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Вертикальное масштабирование

**Gunicorn Workers:**
```python
# Формула: (2 x CPU_CORES) + 1
workers = (multiprocessing.cpu_count() * 2) + 1

# Пример для 4 ядер: 9 workers
gunicorn --workers 9 --bind 0.0.0.0:8060 app:app
```

### Кэширование

**Redis для сессий и кэша:**
```python
from flask_caching import Cache

cache = Cache(app, config={
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_HOST': 'localhost',
    'CACHE_REDIS_PORT': 6379,
    'CACHE_REDIS_DB': 0,
    'CACHE_DEFAULT_TIMEOUT': 300
})

@app.route('/api/rates')
@cache.cached(timeout=3600)  # Кэш на 1 час
def get_rates():
    return get_current_exchange_rate()
```

### Database Connection Pooling

```python
from psycopg2 import pool

connection_pool = pool.ThreadedConnectionPool(
    minconn=5,
    maxconn=20,
    dbname=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD'),
    host=os.getenv('DB_HOST')
)

def get_db_connection():
    return connection_pool.getconn()

def release_db_connection(conn):
    connection_pool.putconn(conn)
```

### Оптимизация запросов

```python
# Используйте EXPLAIN ANALYZE для оптимизации
cursor.execute("EXPLAIN ANALYZE SELECT * FROM orders WHERE status = 'new'")

# Батчинг вставок
def bulk_insert_orders(orders):
    conn = get_db_connection()
    cursor = conn.cursor()

    psycopg2.extras.execute_batch(
        cursor,
        """INSERT INTO orders (user_id, amount, status)
           VALUES (%s, %s, %s)""",
        [(o.user_id, o.amount, o.status) for o in orders],
        page_size=100
    )

    conn.commit()
    release_db_connection(conn)
```

---

## Заключение

Данная архитектура обеспечивает:

✅ **Модульность** - легко добавлять новые функции
✅ **Безопасность** - многоуровневая защита данных
✅ **Масштабируемость** - готовность к росту нагрузки
✅ **Поддерживаемость** - понятная структура и документация
✅ **Мониторинг** - полная видимость состояния системы

### Дальнейшие улучшения

1. **Микросервисная архитектура** - разделение на независимые сервисы
2. **Event-driven архитектура** - использование очередей сообщений (RabbitMQ/Kafka)
3. **GraphQL API** - более гибкий API для фронтенда
4. **Машинное обучение** - прогнозирование спроса и оптимизация цен
5. **Mobile приложения** - нативные iOS/Android приложения

---

**Версия документа:** 1.0
**Дата последнего обновления:** 2025-11-17
**Автор:** System Architect
**Статус:** Production Ready

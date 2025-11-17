# 🚀 China Together - Delivery Calculator

Система калькуляции и управления доставками товаров из Китая с интеграцией Telegram бота и веб-интерфейса.

## 📋 Содержание

- [Возможности](#возможности)
- [Требования](#требования)
- [Быстрый старт](#быстрый-старт)
- [Установка](#установка)
- [Конфигурация](#конфигурация)
- [Запуск](#запуск)
- [API Документация](#api-документация)
- [Архитектура](#архитектура)
- [Разработка](#разработка)

## ✨ Возможности

### Telegram Бот
- ✅ Расчет стоимости доставки в реальном времени
- ✅ Оформление заявок на доставку
- ✅ Уведомления для клиентов и менеджеров
- ✅ История расчетов

### Веб-интерфейс
- ✅ Калькулятор доставки
- ✅ Дашборд заказов
- ✅ Загрузка тарифов (Excel)
- ✅ Генерация PDF с прайс-листом
- ✅ Интеграция с Google Forms

### Интеграции
- ✅ PostgreSQL для хранения данных
- ✅ Google Forms для формализации заявок
- ✅ Telegram API для уведомлений

## 🔧 Требования

- **Python 3.11+**
- **PostgreSQL 12+**
- **4GB RAM минимум**
- **Linux/macOS/Windows**

## ⚡ Быстрый старт

```bash
# Клонирование репозитория
git clone https://github.com/yourusername/delivery-calculator.git
cd delivery-calculator
git checkout main

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate     # Windows

# Установка зависимостей
pip install -r requirements.txt

# Копирование конфигурации
cp .env.example .env
# Отредактируйте .env файл с вашими настройками

# Инициализация базы данных
python -c "from src.database.init_db import init_all_tables; init_all_tables()"

# Запуск приложения
python app.py

# В отдельном терминале запустите бота
python bot.py
```

## 📦 Установка

### 1. Установка PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

### 2. Создание базы данных

```bash
sudo -u postgres psql
```

```sql
CREATE DATABASE delivery_db;
CREATE USER delivery_user WITH PASSWORD 'your_strong_password';
GRANT ALL PRIVILEGES ON DATABASE delivery_db TO delivery_user;
\q
```

### 3. Установка зависимостей Python

```bash
pip install -r requirements.txt
```

## ⚙️ Конфигурация

### Переменные окружения (.env)

Скопируйте файл `.env.example` в `.env` и заполните значения:

```bash
# База данных
DB_NAME=delivery_db
DB_USER=delivery_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Безопасность
SECRET_KEY=your_64_character_secret_key

# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Google Forms
GOOGLE_FORM_URL=your_form_url
```

### Генерация SECRET_KEY

```python
python -c "import secrets; print(secrets.token_hex(32))"
```

## 🚀 Запуск

### Режим разработки

```bash
# Терминал 1 - Web приложение
FLASK_ENV=development python app.py

# Терминал 2 - Telegram бот
python bot.py
```

### Production режим

```bash
# С использованием Gunicorn
gunicorn --workers 4 --bind 0.0.0.0:8060 app:app

# С использованием systemd (см. ARCHITECTURE.md)
sudo systemctl start delivery-api
sudo systemctl start delivery-bot
```

### Docker

```bash
docker-compose up -d
```

## 📚 API Документация

### Расчет стоимости доставки

**Endpoint:** `POST /api/calculate`

**Request:**
```json
{
  "weight": 5.5,
  "volume": 0.5,
  "delivery_type": "air"
}
```

**Response:**
```json
{
  "cost_cny": 450.00,
  "cost_usd": 62.50,
  "exchange_rate": 7.2,
  "delivery_days": 10
}
```

### Создание заказа

**Endpoint:** `POST /api/order`

**Request:**
```json
{
  "email": "customer@example.com",
  "telegram": "@username",
  "supplier_link": "https://supplier.com/product",
  "order_amount": "1000",
  "notes": "Дополнительная информация"
}
```

**Response:**
```json
{
  "order_id": 123,
  "status": "new",
  "created_at": "2025-11-17T12:00:00Z"
}
```

### Получение курса валют

**Endpoint:** `GET /api/rates`

**Response:**
```json
{
  "CNY/USD": 7.2,
  "source": "manual",
  "updated_at": "2025-11-17T10:00:00Z"
}
```

## 🏗️ Архитектура

```
delivery-calculator/
├── src/                        # Исходный код
│   ├── config/                 # Конфигурация
│   │   └── settings.py
│   ├── database/               # Работа с БД
│   │   ├── connection.py       # Пул соединений
│   │   └── init_db.py          # Инициализация схемы
│   ├── services/               # Бизнес-логика
│   │   ├── calculator.py       # Расчеты доставки
│   │   ├── order_service.py    # Управление заказами
│   │   └── notification.py     # Уведомления
│   ├── api/                    # REST API
│   │   └── routes.py
│   ├── bot/                    # Telegram бот
│   │   ├── handlers.py         # Обработчики команд
│   │   └── states.py           # FSM состояния
│   └── utils/                  # Утилиты
│       ├── logger.py           # Логирование
│       └── decorators.py       # Декораторы
├── templates/                  # HTML шаблоны
├── static/                     # Статические файлы
├── tests/                      # Тесты
├── logs/                       # Логи
├── uploads/                    # Загруженные файлы
├── exports/                    # Экспортируемые файлы
├── app.py                      # Главное приложение Flask
├── bot.py                      # Telegram бот
├── requirements.txt            # Зависимости
├── .env.example                # Пример конфигурации
├── ARCHITECTURE.md             # Подробная архитектура
└── README.md                   # Этот файл
```

Подробная документация по архитектуре: [ARCHITECTURE.md](ARCHITECTURE.md)

## 🧪 Разработка

### Структура кода

Проект использует модульную архитектуру:
- **src/config** - конфигурация и настройки
- **src/database** - работа с базой данных
- **src/services** - бизнес-логика
- **src/api** - REST API endpoints
- **src/bot** - Telegram бот
- **src/utils** - утилиты и хелперы

### Запуск тестов

```bash
pytest tests/ -v
```

### Линтинг

```bash
flake8 src/ tests/
black src/ tests/
```

### Миграции БД

```bash
# Создание резервной копии
pg_dump -U delivery_user delivery_db > backup.sql

# Восстановление
psql -U delivery_user delivery_db < backup.sql
```

## 📖 Дополнительная документация

- [ARCHITECTURE.md](ARCHITECTURE.md) - Подробная архитектура системы
- [DEPLOYMENT.md](docs/DEPLOYMENT.md) - Гайд по развертыванию
- [API.md](docs/API.md) - Полная API документация
- [TELEGRAM_BOT.md](docs/TELEGRAM_BOT.md) - Документация по боту

## 🤝 Участие в разработке

1. Fork репозиторий
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📝 Лицензия

Proprietary - China Together © 2025

## 👥 Команда

- **Разработка**: China Together Dev Team
- **Поддержка**: support@chinatogether.ru
- **Telegram**: @ChinaTogetherSupport

---

Made with ❤️ by China Together Team

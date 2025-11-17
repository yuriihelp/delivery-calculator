# Security Fixes for Order Manager

## Критическая проблема: Динамическая генерация SECRET_KEY

### Текущий код (app.py:29):
```python
app.secret_key = secrets.token_hex(16)  # ❌ ПРОБЛЕМА!
```

### Проблема:
- SECRET_KEY генерируется при каждом запуске приложения
- При перезапуске все сессии пользователей сбрасываются
- Пользователи будут вынуждены заново логиниться

### Решение:

Замените строку 29 в `app.py`:

```python
# ❌ Старый код:
app.secret_key = secrets.token_hex(16)

# ✅ Новый код:
load_dotenv()  # Должен быть вызван ПЕРЕД использованием os.getenv

app.secret_key = os.getenv('SECRET_KEY')
if not app.secret_key:
    raise ValueError(
        "SECRET_KEY must be set in .env file! "
        "Generate one with: python -c 'import secrets; print(secrets.token_hex(32))'"
    )
```

### Генерация постоянного SECRET_KEY:

```bash
# 1. Генерация ключа
python -c "import secrets; print(secrets.token_hex(32))"

# 2. Добавьте в .env файл:
SECRET_KEY=generated_key_here
```

## Дополнительные улучшения безопасности

### 1. Конфигурация сессий

Добавьте после создания app:

```python
app.config.update(
    SESSION_COOKIE_SECURE=os.getenv('FLASK_ENV') == 'production',  # HTTPS only
    SESSION_COOKIE_HTTPONLY=True,           # Недоступно для JavaScript
    SESSION_COOKIE_SAMESITE='Lax',          # CSRF защита
    PERMANENT_SESSION_LIFETIME=int(os.getenv('SESSION_LIFETIME', '28800'))  # 8 часов
)
```

### 2. Пул соединений к БД

Замените функцию `connect_to_db()`:

```python
from psycopg2 import pool

# Глобальный пул соединений
connection_pool = None

def init_connection_pool():
    global connection_pool
    connection_pool = pool.ThreadedConnectionPool(
        minconn=1,
        maxconn=20,
        **DB_CONFIG
    )

def get_connection():
    if connection_pool is None:
        init_connection_pool()
    return connection_pool.getconn()

def release_connection(conn):
    connection_pool.putconn(conn)

# Инициализация при старте
init_connection_pool()
```

### 3. Валидация переменных окружения

Добавьте при старте приложения:

```python
REQUIRED_ENV_VARS = ['DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DB_HOST', 'SECRET_KEY']

def validate_config():
    missing = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

validate_config()
```

### 4. Rate Limiting для API

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["1000 per day", "200 per hour"]
)

@app.route("/api/orders")
@limiter.limit("100 per hour")
def get_orders():
    # ...
```

### 5. Логирование действий безопасности

Добавьте в `log_user_action()`:

```python
def log_security_event(event_type, details=None):
    """Логирование событий безопасности"""
    security_logger = logging.getLogger('security')
    security_logger.warning(f"SECURITY EVENT: {event_type}", extra={
        'user': session.get('user_email'),
        'ip': request.remote_addr,
        'timestamp': datetime.now().isoformat(),
        'details': details
    })

# Использование:
log_security_event('failed_login', {'email': email})
log_security_event('unauthorized_access', {'endpoint': request.endpoint})
```

## Приоритет исправлений

### Критический приоритет (сделайте немедленно):
1. ✅ Исправить SECRET_KEY (сессии сбрасываются при рестарте)
2. ✅ Добавить валидацию переменных окружения
3. ✅ Настроить безопасные куки (HTTPS, HttpOnly)

### Высокий приоритет:
4. Добавить пул соединений к БД
5. Настроить rate limiting
6. Улучшить логирование безопасности

### Средний приоритет:
7. Добавить мониторинг с Sentry
8. Настроить резервное копирование
9. Добавить unit тесты

## Проверка исправлений

После внесения изменений проверьте:

```bash
# 1. SECRET_KEY не меняется между запусками
python app.py  # Запуск 1
# Запомните session cookie
python app.py  # Запуск 2
# Session cookie должен работать

# 2. Переменные окружения валидируются
# Удалите SECRET_KEY из .env
python app.py  # Должна быть ошибка

# 3. Сессии имеют правильные настройки
# Проверьте в браузере Developer Tools -> Application -> Cookies
# Должны быть флаги: HttpOnly, Secure (если HTTPS), SameSite=Lax
```

## Дополнительная документация

- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/2.3.x/security/)
- [PostgreSQL Connection Pooling](https://www.psycopg.org/docs/pool.html)

---

**Дата создания**: 2025-11-17
**Статус**: Требует немедленного исправления
**Приоритет**: КРИТИЧЕСКИЙ

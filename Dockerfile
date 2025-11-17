# =============================================================================
# China Together Order Manager - Dockerfile
# =============================================================================

FROM python:3.11-slim

# Метаданные
LABEL maintainer="China Together Team <support@chinatogether.ru>"
LABEL version="1.0"
LABEL description="Order Management System for China Together"

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Создание рабочей директории
WORKDIR /app

# Копирование requirements.txt и установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY . .

# Создание необходимых директорий
RUN mkdir -p logs uploads exports backups

# Создание non-root пользователя
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Переключение на non-root пользователя
USER appuser

# Порт приложения
EXPOSE 8060

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8060/health')"

# Запуск приложения
CMD ["gunicorn", "--bind", "0.0.0.0:8060", "--workers", "4", "--timeout", "120", "app:app"]

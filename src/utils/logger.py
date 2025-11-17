"""
Система логирования China Together Delivery System
"""
import logging
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import os
from src.config.settings import config


def setup_logging(app=None):
    """
    Настройка системы логирования

    Args:
        app: Flask приложение (опционально)
    """
    # Создание директории для логов
    os.makedirs(config.LOG_FOLDER, exist_ok=True)

    # Формат логов
    detailed_formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(message)s'
    )

    simple_formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] - %(message)s'
    )

    # =============================================================================
    # ОСНОВНОЙ ЛОГ - app.log
    # =============================================================================
    app_handler = RotatingFileHandler(
        os.path.join(config.LOG_FOLDER, 'app.log'),
        maxBytes=10485760,  # 10MB
        backupCount=10,
        encoding='utf-8'
    )
    app_handler.setFormatter(detailed_formatter)
    app_handler.setLevel(logging.INFO)

    # =============================================================================
    # ЛОГ ОШИБОК - error.log
    # =============================================================================
    error_handler = RotatingFileHandler(
        os.path.join(config.LOG_FOLDER, 'error.log'),
        maxBytes=10485760,
        backupCount=10,
        encoding='utf-8'
    )
    error_handler.setFormatter(detailed_formatter)
    error_handler.setLevel(logging.ERROR)

    # =============================================================================
    # ЛОГ БЕЗОПАСНОСТИ - security.log (ротация каждый день)
    # =============================================================================
    security_handler = TimedRotatingFileHandler(
        os.path.join(config.LOG_FOLDER, 'security.log'),
        when='midnight',
        interval=1,
        backupCount=90,
        encoding='utf-8'
    )
    security_handler.setFormatter(detailed_formatter)
    security_handler.setLevel(logging.WARNING)

    # =============================================================================
    # ЛОГ API - api.log
    # =============================================================================
    api_handler = RotatingFileHandler(
        os.path.join(config.LOG_FOLDER, 'api.log'),
        maxBytes=10485760,
        backupCount=5,
        encoding='utf-8'
    )
    api_handler.setFormatter(detailed_formatter)
    api_handler.setLevel(logging.INFO)

    # =============================================================================
    # КОНСОЛЬНЫЙ ВЫВОД
    # =============================================================================
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(simple_formatter)
    console_handler.setLevel(logging.DEBUG if config.DEBUG else logging.INFO)

    # =============================================================================
    # НАСТРОЙКА ЛОГГЕРОВ
    # =============================================================================

    # Корневой логгер
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, config.LOG_LEVEL))
    root_logger.addHandler(app_handler)
    root_logger.addHandler(error_handler)
    root_logger.addHandler(console_handler)

    # Логгер безопасности
    security_logger = logging.getLogger('security')
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.WARNING)

    # Логгер API
    api_logger = logging.getLogger('api')
    api_logger.addHandler(api_handler)
    api_logger.setLevel(logging.INFO)

    # Настройка Flask logger
    if app:
        app.logger.addHandler(app_handler)
        app.logger.addHandler(error_handler)
        app.logger.addHandler(console_handler)
        app.logger.setLevel(getattr(logging, config.LOG_LEVEL))

    logging.info("✅ Logging system initialized")


def get_logger(name: str) -> logging.Logger:
    """
    Получение именованного логгера

    Args:
        name: Имя логгера

    Returns:
        logging.Logger: Настроенный логгер
    """
    return logging.getLogger(name)

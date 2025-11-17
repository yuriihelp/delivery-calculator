"""
Конфигурация приложения China Together Delivery System
"""
import os
from dotenv import load_dotenv
from typing import Dict, Any
import logging

# Загрузка переменных окружения
load_dotenv()

logger = logging.getLogger(__name__)


class ConfigValidationError(Exception):
    """Ошибка валидации конфигурации"""
    pass


class Config:
    """Базовая конфигурация"""

    # =============================================================================
    # REQUIRED VARIABLES - Обязательные переменные
    # =============================================================================

    REQUIRED_ENV_VARS = [
        'DB_NAME',
        'DB_USER',
        'DB_PASSWORD',
        'DB_HOST',
        'SECRET_KEY',
    ]

    # =============================================================================
    # DATABASE
    # =============================================================================

    DB_NAME = os.getenv('DB_NAME')
    DB_USER = os.getenv('DB_USER')
    DB_PASSWORD = os.getenv('DB_PASSWORD')
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_TIMEOUT = int(os.getenv('DB_TIMEOUT', '10'))

    @property
    def DATABASE_CONFIG(self) -> Dict[str, Any]:
        """Конфигурация базы данных"""
        return {
            'dbname': self.DB_NAME,
            'user': self.DB_USER,
            'password': self.DB_PASSWORD,
            'host': self.DB_HOST,
            'port': self.DB_PORT,
            'connect_timeout': self.DB_TIMEOUT
        }

    # =============================================================================
    # SECURITY
    # =============================================================================

    SECRET_KEY = os.getenv('SECRET_KEY')
    ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY')

    # =============================================================================
    # TELEGRAM
    # =============================================================================

    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
    TELEGRAM_DIRECTOR_CHAT_ID = os.getenv('TELEGRAM_DIRECTOR_CHAT_ID')

    # =============================================================================
    # GOOGLE FORMS
    # =============================================================================

    GOOGLE_FORM_URL = os.getenv('GOOGLE_FORM_URL')

    # =============================================================================
    # APPLICATION
    # =============================================================================

    FLASK_ENV = os.getenv('FLASK_ENV', 'production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    APP_PORT = int(os.getenv('APP_PORT', '8060'))
    APP_HOST = os.getenv('APP_HOST', '0.0.0.0')

    # =============================================================================
    # PATHS
    # =============================================================================

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', os.path.join(BASE_DIR, 'uploads'))
    PDF_FOLDER = os.getenv('PDF_FOLDER', os.path.join(BASE_DIR, 'exports'))
    LOG_FOLDER = os.getenv('LOG_FOLDER', os.path.join(BASE_DIR, 'logs'))
    BACKUP_FOLDER = os.getenv('BACKUP_FOLDER', os.path.join(BASE_DIR, 'backups'))

    # =============================================================================
    # EMAIL (опционально)
    # =============================================================================

    SMTP_HOST = os.getenv('SMTP_HOST')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER = os.getenv('SMTP_USER')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    SMTP_USE_TLS = os.getenv('SMTP_USE_TLS', 'True').lower() == 'true'
    FROM_EMAIL = os.getenv('FROM_EMAIL')

    # =============================================================================
    # LOGGING
    # =============================================================================

    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
    SENTRY_DSN = os.getenv('SENTRY_DSN')

    # =============================================================================
    # REDIS (опционально)
    # =============================================================================

    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))
    REDIS_DB = int(os.getenv('REDIS_DB', '0'))
    REDIS_PASSWORD = os.getenv('REDIS_PASSWORD')

    # =============================================================================
    # RATE LIMITING
    # =============================================================================

    RATE_LIMIT_PER_DAY = int(os.getenv('RATE_LIMIT_PER_DAY', '200'))
    RATE_LIMIT_PER_HOUR = int(os.getenv('RATE_LIMIT_PER_HOUR', '50'))
    RATE_LIMIT_PER_MINUTE = int(os.getenv('RATE_LIMIT_PER_MINUTE', '10'))

    # =============================================================================
    # CORS
    # =============================================================================

    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')

    # =============================================================================
    # SESSION
    # =============================================================================

    SESSION_LIFETIME = int(os.getenv('SESSION_LIFETIME', '28800'))  # 8 часов

    # =============================================================================
    # BACKUP
    # =============================================================================

    BACKUP_RETENTION_DAYS = int(os.getenv('BACKUP_RETENTION_DAYS', '30'))

    # =============================================================================
    # METHODS
    # =============================================================================

    @classmethod
    def validate(cls) -> None:
        """Валидация обязательных переменных окружения"""
        missing_vars = []

        for var in cls.REQUIRED_ENV_VARS:
            if not getattr(cls, var):
                missing_vars.append(var)

        if missing_vars:
            error_message = (
                f"Отсутствуют обязательные переменные окружения: {', '.join(missing_vars)}\n"
                f"Проверьте файл .env или установите переменные окружения."
            )
            logger.error(error_message)
            raise ConfigValidationError(error_message)

        logger.info("✅ Конфигурация успешно валидирована")

    @classmethod
    def ensure_directories(cls) -> None:
        """Создание необходимых директорий"""
        directories = [
            cls.UPLOAD_FOLDER,
            cls.PDF_FOLDER,
            cls.LOG_FOLDER,
            cls.BACKUP_FOLDER
        ]

        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                logger.info(f"📁 Создана директория: {directory}")

    @classmethod
    def get_flask_config(cls) -> Dict[str, Any]:
        """Получение конфигурации для Flask"""
        return {
            'SECRET_KEY': cls.SECRET_KEY,
            'DEBUG': cls.DEBUG,
            'UPLOAD_FOLDER': cls.UPLOAD_FOLDER,
            'MAX_CONTENT_LENGTH': 16 * 1024 * 1024,  # 16MB
            'SESSION_COOKIE_SECURE': cls.FLASK_ENV == 'production',
            'SESSION_COOKIE_HTTPONLY': True,
            'SESSION_COOKIE_SAMESITE': 'Lax',
            'PERMANENT_SESSION_LIFETIME': cls.SESSION_LIFETIME,
        }

    @classmethod
    def display_config(cls) -> None:
        """Отображение текущей конфигурации (без секретов)"""
        logger.info("=" * 80)
        logger.info("CHINA TOGETHER DELIVERY SYSTEM - CONFIGURATION")
        logger.info("=" * 80)
        logger.info(f"Environment: {cls.FLASK_ENV}")
        logger.info(f"Debug: {cls.DEBUG}")
        logger.info(f"Database: {cls.DB_NAME}@{cls.DB_HOST}:{cls.DB_PORT}")
        logger.info(f"App Host: {cls.APP_HOST}:{cls.APP_PORT}")
        logger.info(f"Upload Folder: {cls.UPLOAD_FOLDER}")
        logger.info(f"PDF Folder: {cls.PDF_FOLDER}")
        logger.info(f"Log Level: {cls.LOG_LEVEL}")
        logger.info(f"Telegram Bot: {'Configured' if cls.TELEGRAM_BOT_TOKEN else 'Not configured'}")
        logger.info(f"Google Forms: {'Configured' if cls.GOOGLE_FORM_URL else 'Not configured'}")
        logger.info("=" * 80)


class DevelopmentConfig(Config):
    """Конфигурация для разработки"""
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    """Конфигурация для production"""
    DEBUG = False
    FLASK_ENV = 'production'


class TestingConfig(Config):
    """Конфигурация для тестирования"""
    TESTING = True
    DEBUG = True
    FLASK_ENV = 'testing'
    DB_NAME = 'delivery_db_test'


def get_config() -> Config:
    """Получение конфигурации в зависимости от окружения"""
    env = os.getenv('FLASK_ENV', 'production').lower()

    config_map = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig,
    }

    config_class = config_map.get(env, ProductionConfig)
    return config_class()


# Глобальный экземпляр конфигурации
config = get_config()

# Валидация при импорте
try:
    config.validate()
    config.ensure_directories()
except ConfigValidationError as e:
    logger.warning(f"⚠️  Конфигурация не валидна: {e}")
    logger.warning("Приложение может работать некорректно!")

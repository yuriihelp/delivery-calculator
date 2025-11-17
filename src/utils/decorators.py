"""
Декораторы для обработки ошибок и безопасности
"""
import psycopg2
import logging
from functools import wraps
from typing import Callable, Any

logger = logging.getLogger(__name__)


def handle_db_errors(func: Callable) -> Callable:
    """
    Декоратор для обработки ошибок базы данных

    Args:
        func: Функция для оборачивания

    Returns:
        Обернутая функция с обработкой ошибок
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except psycopg2.OperationalError as e:
            logger.error(f"❌ Database connection error in {func.__name__}: {e}")
            raise
        except psycopg2.IntegrityError as e:
            logger.error(f"❌ Database integrity error in {func.__name__}: {e}")
            raise
        except psycopg2.DatabaseError as e:
            logger.error(f"❌ Database error in {func.__name__}: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ Unexpected error in {func.__name__}: {e}", exc_info=True)
            return None
    return wrapper


def log_execution(func: Callable) -> Callable:
    """
    Декоратор для логирования выполнения функции

    Args:
        func: Функция для логирования

    Returns:
        Обернутая функция
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f"🔵 Executing {func.__name__}")
        try:
            result = func(*args, **kwargs)
            logger.info(f"✅ {func.__name__} completed successfully")
            return result
        except Exception as e:
            logger.error(f"❌ {func.__name__} failed: {e}")
            raise
    return wrapper


def retry_on_failure(max_attempts: int = 3, delay: int = 1):
    """
    Декоратор для повторной попытки выполнения при ошибке

    Args:
        max_attempts: Максимальное количество попыток
        delay: Задержка между попытками (секунды)

    Returns:
        Декоратор
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            import time
            last_exception = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    logger.warning(
                        f"⚠️  {func.__name__} failed (attempt {attempt}/{max_attempts}): {e}"
                    )
                    if attempt < max_attempts:
                        time.sleep(delay * attempt)  # Exponential backoff

            logger.error(f"❌ {func.__name__} failed after {max_attempts} attempts")
            raise last_exception

        return wrapper
    return decorator


def validate_input(schema):
    """
    Декоратор для валидации входных данных с помощью Marshmallow

    Args:
        schema: Marshmallow схема для валидации

    Returns:
        Декоратор
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            from marshmallow import ValidationError

            # Получаем данные для валидации
            data = kwargs.get('data') or (args[0] if args else {})

            try:
                validated_data = schema().load(data)
                kwargs['validated_data'] = validated_data
                return func(*args, **kwargs)
            except ValidationError as e:
                logger.error(f"❌ Validation error in {func.__name__}: {e.messages}")
                raise ValueError(f"Invalid input data: {e.messages}")

        return wrapper
    return decorator


def measure_time(func: Callable) -> Callable:
    """
    Декоратор для измерения времени выполнения функции

    Args:
        func: Функция для измерения

    Returns:
        Обернутая функция
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        import time
        start_time = time.time()

        result = func(*args, **kwargs)

        end_time = time.time()
        execution_time = end_time - start_time

        logger.info(f"⏱️  {func.__name__} executed in {execution_time:.4f} seconds")

        return result
    return wrapper

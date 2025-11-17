"""
Модуль для работы с подключением к базе данных
"""
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import logging
from typing import Optional
from src.config.settings import config

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Класс для управления подключениями к БД"""

    _connection_pool: Optional[pool.ThreadedConnectionPool] = None

    @classmethod
    def init_pool(cls, minconn: int = 1, maxconn: int = 20) -> None:
        """
        Инициализация пула подключений

        Args:
            minconn: Минимальное количество подключений
            maxconn: Максимальное количество подключений
        """
        if cls._connection_pool is not None:
            logger.warning("Connection pool already initialized")
            return

        try:
            cls._connection_pool = pool.ThreadedConnectionPool(
                minconn=minconn,
                maxconn=maxconn,
                **config.DATABASE_CONFIG
            )
            logger.info(f"✅ Database connection pool initialized (min={minconn}, max={maxconn})")
        except Exception as e:
            logger.error(f"❌ Failed to initialize connection pool: {e}")
            raise

    @classmethod
    def get_connection(cls):
        """
        Получение подключения из пула

        Returns:
            psycopg2.connection: Подключение к базе данных
        """
        if cls._connection_pool is None:
            cls.init_pool()

        try:
            conn = cls._connection_pool.getconn()
            return conn
        except Exception as e:
            logger.error(f"❌ Failed to get connection from pool: {e}")
            raise

    @classmethod
    def release_connection(cls, conn) -> None:
        """
        Возврат подключения в пул

        Args:
            conn: Подключение к базе данных
        """
        if cls._connection_pool is None:
            logger.warning("Connection pool not initialized")
            return

        try:
            cls._connection_pool.putconn(conn)
        except Exception as e:
            logger.error(f"❌ Failed to release connection: {e}")

    @classmethod
    def close_all_connections(cls) -> None:
        """Закрытие всех подключений в пуле"""
        if cls._connection_pool is not None:
            cls._connection_pool.closeall()
            cls._connection_pool = None
            logger.info("✅ All database connections closed")


@contextmanager
def get_db_connection():
    """
    Context manager для работы с подключением к БД

    Usage:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users")
            # ...
    """
    conn = DatabaseConnection.get_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        DatabaseConnection.release_connection(conn)


@contextmanager
def get_db_cursor(dict_cursor: bool = False):
    """
    Context manager для работы с курсором

    Args:
        dict_cursor: Если True, возвращает RealDictCursor

    Usage:
        with get_db_cursor() as cursor:
            cursor.execute("SELECT * FROM users")
            users = cursor.fetchall()
    """
    with get_db_connection() as conn:
        cursor_factory = RealDictCursor if dict_cursor else None
        cursor = conn.cursor(cursor_factory=cursor_factory)
        try:
            yield cursor
        finally:
            cursor.close()


def connect_to_db():
    """
    Создание нового подключения к БД (для обратной совместимости)

    Returns:
        psycopg2.connection: Подключение к базе данных
    """
    try:
        conn = psycopg2.connect(**config.DATABASE_CONFIG)
        return conn
    except Exception as e:
        logger.error(f"❌ Failed to connect to database: {e}")
        raise


def test_connection() -> bool:
    """
    Проверка подключения к базе данных

    Returns:
        bool: True если подключение успешно
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute('SELECT 1')
            result = cursor.fetchone()
            if result:
                logger.info("✅ Database connection test successful")
                return True
    except Exception as e:
        logger.error(f"❌ Database connection test failed: {e}")
        return False

    return False


def execute_query(query: str, params: tuple = None, fetch: str = 'all', dict_cursor: bool = False):
    """
    Выполнение SQL запроса

    Args:
        query: SQL запрос
        params: Параметры запроса
        fetch: Тип возврата данных ('all', 'one', 'none')
        dict_cursor: Использовать RealDictCursor

    Returns:
        Результат запроса в зависимости от параметра fetch
    """
    with get_db_cursor(dict_cursor=dict_cursor) as cursor:
        cursor.execute(query, params)

        if fetch == 'one':
            return cursor.fetchone()
        elif fetch == 'all':
            return cursor.fetchall()
        elif fetch == 'none':
            return None
        else:
            raise ValueError(f"Invalid fetch type: {fetch}")


def execute_many(query: str, params_list: list) -> None:
    """
    Выполнение множественных вставок

    Args:
        query: SQL запрос
        params_list: Список параметров для каждой вставки
    """
    with get_db_cursor() as cursor:
        psycopg2.extras.execute_batch(cursor, query, params_list, page_size=100)


# Инициализация пула при импорте модуля
try:
    DatabaseConnection.init_pool()
except Exception as e:
    logger.warning(f"Failed to initialize connection pool on import: {e}")

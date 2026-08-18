# database.py

import pymysql
from routes.database_route import load_db_config


def get_connection():
    """
    Create and return a MySQL database connection.
    """

    try:
        db_cfg = load_db_config()
        connection = pymysql.connect(
            host=db_cfg.get("host"),
            port=int(db_cfg.get("port", 3306)),
            user=db_cfg.get("user"),
            password=db_cfg.get("password"),
            database=db_cfg.get("database"),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False
        )

        return connection

    except Exception as e:
        print("Database Connection Error")
        print(str(e))
        return None


def execute_select(query, values=None):
    """
    Execute SELECT query.
    Returns list of rows.
    """

    conn = get_connection()

    if conn is None:
        return []

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, values)
            result = cursor.fetchall()

        return result

    except Exception as e:
        print(e)
        return []

    finally:
        conn.close()


def execute_one(query, values=None):
    """
    Execute SELECT query and return single row.
    """

    conn = get_connection()

    if conn is None:
        return None

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, values)
            result = cursor.fetchone()

        return result

    except Exception as e:
        print(e)
        return None

    finally:
        conn.close()


def execute_insert(query, values=None):
    """
    Execute INSERT query.
    Returns inserted id.
    """

    conn = get_connection()

    if conn is None:
        return 0

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, values)
            conn.commit()

            return cursor.lastrowid

    except Exception as e:
        conn.rollback()
        print(e)
        return 0

    finally:
        conn.close()


def execute_update(query, values=None):
    """
    Execute UPDATE / DELETE query.
    Returns affected rows.
    """

    conn = get_connection()

    if conn is None:
        return 0

    try:
        with conn.cursor() as cursor:
            affected = cursor.execute(query, values)
            conn.commit()

            return affected

    except Exception as e:
        conn.rollback()
        print(e)
        return 0

    finally:
        conn.close()
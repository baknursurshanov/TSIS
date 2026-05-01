import psycopg2
from config import config

def get_connection():
    # настройки из database.ini
    params = config()

    # подключение к базе данных
    return psycopg2.connect(**params)

def test_connection():
    conn = None

    try:
        conn = get_connection()
        print("Connected to PostgreSQL")
    except Exception as error:
        print(error)
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    test_connection()
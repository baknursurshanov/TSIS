# db.py
# работа с базой данных

import psycopg2
from config import DB_CONFIG


# подключение к базе
def get_connection():
    return psycopg2.connect(**DB_CONFIG)


# создание таблиц
def init_db():
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS game_sessions (
                id SERIAL PRIMARY KEY,
                player_id INTEGER REFERENCES players(id),
                score INTEGER NOT NULL,
                level_reached INTEGER NOT NULL,
                played_at TIMESTAMP DEFAULT NOW()
            );
        """)

        conn.commit()
        cur.close()
        conn.close()

    except Exception as error:
        print("DB init error:", error)


# получение id игрока
def get_player_id(username):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO players (username)
            VALUES (%s)
            ON CONFLICT (username)
            DO UPDATE SET username = EXCLUDED.username
            RETURNING id;
        """, (username,))

        player_id = cur.fetchone()[0]

        conn.commit()
        cur.close()
        conn.close()

        return player_id

    except Exception as error:
        print("DB player error:", error)
        return None


# сохранение результата
def save_game_session(username, score, level):
    try:
        player_id = get_player_id(username)

        if player_id is None:
            return False

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO game_sessions (player_id, score, level_reached)
            VALUES (%s, %s, %s);
        """, (player_id, score, level))

        conn.commit()
        cur.close()
        conn.close()

        return True

    except Exception as error:
        print("DB save error:", error)
        return False


# топ 10 игроков
def get_top_scores():
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                players.username,
                game_sessions.score,
                game_sessions.level_reached,
                TO_CHAR(game_sessions.played_at, 'YYYY-MM-DD HH24:MI')
            FROM game_sessions
            JOIN players ON players.id = game_sessions.player_id
            ORDER BY game_sessions.score DESC
            LIMIT 10;
        """)

        rows = cur.fetchall()

        cur.close()
        conn.close()

        return rows

    except Exception as error:
        print("DB leaderboard error:", error)
        return []


# личный рекорд игрока
def get_personal_best(username):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT COALESCE(MAX(game_sessions.score), 0)
            FROM game_sessions
            JOIN players ON players.id = game_sessions.player_id
            WHERE players.username = %s;
        """, (username,))

        best_score = cur.fetchone()[0]

        cur.close()
        conn.close()

        return best_score

    except Exception as error:
        print("DB best score error:", error)
        return 0
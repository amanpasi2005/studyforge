import sqlite3
from datetime import datetime
from hashlib import sha256

DB_NAME = "studyforge.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str):
    return sha256(password.encode()).hexdigest()


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        xp INTEGER DEFAULT 0,
        streak INTEGER DEFAULT 0,
        games_played INTEGER DEFAULT 0,
        best_score INTEGER DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        description TEXT,
        icon TEXT,
        UNIQUE(user_id, title)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS quiz_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        score INTEGER,
        total_questions INTEGER,
        xp_earned INTEGER,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


def create_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            INSERT INTO users (username, password)
            VALUES (?, ?)
            """,
            (username, hash_password(password))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT * FROM users
        WHERE username=? AND password=?
        """,
        (username, hash_password(password))
    )

    user = cur.fetchone()
    conn.close()

    return dict(user) if user else None


def get_user(user_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE id=?", (user_id,))
    row = cur.fetchone()
    conn.close()

    return dict(row) if row else None


def get_level(xp):
    return xp // 500 + 1


def unlock_achievement(user_id, title, description, icon):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT OR IGNORE INTO achievements
        (user_id, title, description, icon)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, title, description, icon)
    )

    conn.commit()
    conn.close()


def get_achievements(user_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT title, description, icon
        FROM achievements
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def update_after_quiz(user_id, score, total_questions):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT xp, streak, games_played, best_score
        FROM users
        WHERE id=?
        """,
        (user_id,)
    )

    player = cur.fetchone()

    xp = player["xp"]
    games_played = player["games_played"]
    best_score = player["best_score"]

    xp_earned = score * 20

    if score == total_questions:
        xp_earned += 50

    xp += xp_earned
    games_played += 1
    best_score = max(best_score, score)

    cur.execute(
        """
        UPDATE users
        SET xp=?, games_played=?, best_score=?
        WHERE id=?
        """,
        (xp, games_played, best_score, user_id)
    )

    cur.execute(
        """
        INSERT INTO quiz_history
        (user_id, score, total_questions, xp_earned, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            user_id,
            score,
            total_questions,
            xp_earned,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    conn.commit()
    conn.close()

    if games_played >= 1:
        unlock_achievement(user_id, "First Quiz", "Completed your first quiz", "🥇")

    if games_played >= 5:
        unlock_achievement(user_id, "Quiz Explorer", "Completed 5 quizzes", "🎮")

    if xp >= 500:
        unlock_achievement(user_id, "Level 2", "Reached 500 XP", "⚡")

    if score == total_questions:
        unlock_achievement(user_id, "Perfect Score", "Answered all questions correctly", "🎯")

    return {
        "score": score,
        "total": total_questions,
        "xp_earned": xp_earned,
        "total_xp": xp,
        "level": get_level(xp)
    }


def get_quiz_history(user_id, limit=10):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT score, total_questions, xp_earned, created_at
        FROM quiz_history
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT ?
        """,
        (user_id, limit)
    )

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def get_leaderboard(limit=10):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT username, xp, streak, games_played
        FROM users
        ORDER BY xp DESC, streak DESC
        LIMIT ?
        """,
        (limit,)
    )

    rows = cur.fetchall()
    conn.close()

    leaderboard = []

    for i, row in enumerate(rows, start=1):
        leaderboard.append({
            "rank": i,
            "name": row["username"],
            "xp": row["xp"],
            "streak": row["streak"],
            "games_played": row["games_played"],
            "level": get_level(row["xp"])
        })

    return leaderboard
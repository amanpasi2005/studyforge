import sqlite3

DB_NAME = "studyforge.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS player (
        id INTEGER PRIMARY KEY,
        name TEXT,
        xp INTEGER,
        streak INTEGER,
        games_played INTEGER,
        best_score INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT UNIQUE,
        description TEXT,
        icon TEXT
    )
    """)

    cur.execute("""
    INSERT OR IGNORE INTO player
    (id, name, xp, streak, games_played, best_score)
    VALUES (1, 'Aman', 1690, 7, 2, 5)
    """)

    conn.commit()
    conn.close()


def get_player():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute(
        "SELECT name, xp, streak, games_played, best_score FROM player WHERE id=1"
    )

    row = cur.fetchone()
    conn.close()

    return dict(row)


def unlock_achievement(title, description, icon):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        """
        INSERT OR IGNORE INTO achievements (title, description, icon)
        VALUES (?, ?, ?)
        """,
        (title, description, icon)
    )

    conn.commit()
    conn.close()


def get_achievements():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute(
        "SELECT title, description, icon FROM achievements ORDER BY id DESC"
    )

    rows = cur.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def update_after_game(score):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "SELECT xp, streak, games_played, best_score FROM player WHERE id=1"
    )

    xp, streak, games_played, best_score = cur.fetchone()

    xp += score * 50
    games_played += 1
    best_score = max(best_score, score)

    cur.execute(
        """
        UPDATE player
        SET xp=?, streak=?, games_played=?, best_score=?
        WHERE id=1
        """,
        (xp, streak, games_played, best_score)
    )

    conn.commit()
    conn.close()

    if games_played >= 1:
        unlock_achievement(
            "First Win",
            "Completed your first game",
            "🥇"
        )

    if games_played >= 5:
        unlock_achievement(
            "Gamer",
            "Played 5 games",
            "🎮"
        )

    if xp >= 2000:
        unlock_achievement(
            "XP Hunter",
            "Reached 2000 XP",
            "⚡"
        )

    if score == 5:
        unlock_achievement(
            "Perfect Score",
            "Scored 5/5 in Knowledge Rush",
            "🎯"
        )
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.database import init_db, get_player, get_achievements
from app.routes.games import router as games_router
from app.routes.notes import router as notes_router

app = FastAPI(
    title="StudyForge",
    description="Turn your notes into games. Turn games into knowledge.",
    version="0.1.0",
)

# Initialize database
init_db()

# Include game routes
app.include_router(games_router)
app.include_router(notes_router)


@app.get("/", response_class=HTMLResponse)
async def home():
    player = get_player()
    achievements = get_achievements()
    level = player["xp"] // 500 + 1
    current_level_xp = player["xp"] % 500
    next_level_xp = 500
    xp_left = next_level_xp - current_level_xp
    progress_percent = (current_level_xp / next_level_xp) * 100

    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>StudyForge Dashboard</title>

    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: Arial, sans-serif;
            background: #0b1020;
            color: white;
            min-height: 100vh;
        }}

        .container {{
            max-width: 1100px;
            margin: 0 auto;
            padding: 40px 20px;
        }}

        .topbar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }}

        .welcome h1 {{
            font-size: 34px;
            margin-bottom: 8px;
        }}

        .welcome p {{
            color: #94a3b8;
        }}

        .avatar {{
            width: 48px;
            height: 48px;
            border-radius: 50%;
            background: linear-gradient(135deg, #7c5cff, #25d0ff);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 18px;
        }}

        .level-card {{
            background: linear-gradient(135deg, #171d35, #1d2442);
            border: 1px solid #323d67;
            border-radius: 22px;
            padding: 24px;
            margin-bottom: 30px;
        }}

        .level-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 18px;
        }}

        .level-badge {{
            display: inline-block;
            background: #30295d;
            color: #b9a8ff;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 12px;
            margin-bottom: 10px;
            font-weight: 700;
        }}

        .level-progress {{
            height: 10px;
            background: #252e48;
            border-radius: 999px;
            overflow: hidden;
        }}

        .level-progress-bar {{
            width: 84%;
            height: 100%;
            background: linear-gradient(90deg, #7c5cff, #25d0ff);
        }}

        .stats {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }}

        .card {{
            background: #11182d;
            border: 1px solid #202a45;
            border-radius: 18px;
            padding: 24px;
        }}

        .icon {{
            font-size: 28px;
            margin-bottom: 12px;
        }}

        .label {{
            color: #94a3b8;
            font-size: 14px;
            margin-bottom: 8px;
        }}

        .value {{
            font-size: 30px;
            font-weight: 800;
        }}

        .main {{
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 24px;
        }}

        .section-title {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }}

        .section-title a {{
            color: #9b8cff;
            text-decoration: none;
        }}

        .game-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
        }}

        .game-link {{
            text-decoration: none;
            color: inherit;
        }}

        .game {{
            background: #171f38;
            border: 1px solid #2a3356;
            border-radius: 16px;
            padding: 20px;
            transition: 0.2s;
        }}

        .game:hover {{
            transform: translateY(-3px);
            border-color: #7c5cff;
        }}

        .game h3 {{
            margin-bottom: 6px;
        }}

        .game p {{
            color: #94a3b8;
            font-size: 14px;
        }}

        .mission {{
            background: linear-gradient(135deg, #1b2140, #171d35);
            border: 1px solid #323d67;
        }}

        .badge {{
            display: inline-block;
            background: #30295d;
            color: #b9a8ff;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 12px;
            margin-bottom: 14px;
        }}

        .btn {{
            display: inline-block;
            background: #7c5cff;
            color: white;
            text-decoration: none;
            padding: 12px 18px;
            border-radius: 12px;
            font-weight: bold;
            margin-top: 18px;
        }}
    </style>
</head>

<body>

<div class="container">

    <div class="topbar">
        <div class="welcome">
            <h1>StudyForge — Gamified Learning Platform 🚀</h1>
            <p>FastAPI + SQLite + JavaScript powered study gamification system.</p>
        </div>

        <div class="avatar">A</div>
    </div>

    <div class="level-card">
        <div class="level-header">
            <div>
                <div class="level-badge">🎖️ Level {level} Scholar</div>
                <h2>Knowledge Progress</h2>
                <p>{current_level_xp} / {next_level_xp} XP</p>
            </div>

            <div style="text-align:right;">
                <div style="font-size:32px;font-weight:800;">{level}</div>
                <small style="color:#aab3cf;">{xp_left} XP left</small>
            </div>
        </div>

        <div class="level-progress">
            <div class="level-progress-bar" style="width:{progress_percent}%"></div>
        </div>
    </div>

    <div class="stats">

        <div class="card">
            <div class="icon">🔥</div>
            <div class="label">Daily Streak</div>
            <div class="value">{player["streak"]}</div>
        </div>

        <div class="card">
            <div class="icon">⚡</div>
            <div class="label">Total XP</div>
            <div class="value">{player["xp"]}</div>
        </div>

        <div class="card">
            <div class="icon">🏆</div>
            <div class="label">Best Score</div>
            <div class="value">{player["best_score"]}</div>
        </div>

        <div class="card">
            <div class="icon">🎮</div>
            <div class="label">Games Played</div>
            <div class="value">{player["games_played"]}</div>
        </div>

    </div>

    <div class="main">

        <div class="card">

            <div class="section-title">
                <h2>🎮 Quick Games</h2>
                <a href="/games">Game Hub →</a>
            </div>

            <div class="game-grid">

                <a href="/games/knowledge-rush" class="game-link">
                    <div class="game">
                        <div class="icon">⚡</div>
                        <h3>Knowledge Rush</h3>
                        <p>Fast questions & combo XP and leaderboard-style progress.</p>
                    </div>
                </a>

                <div class="game">
                    <div class="icon">🔤</div>
                    <h3>Word Forge</h3>
                    <p>Master vocabulary through meanings and smart challenges.</p>
                </div>

                <div class="game">
                    <div class="icon">🧠</div>
                    <h3>Memory Matrix</h3>
                    <p>Match concepts, formulas and definitions from your notes.</p>
                </div>

                <div class="game">
                    <div class="icon">⌨️</div>
                    <h3>Typing Lab</h3>
                    <p>Improve your typing speed with study-related content.</p>
                </div>

                <<a href="/notes/upload" class="game-link">
    <div class="game">
        <div class="icon">📝</div>
        <h3>Study Notes</h3>
        <p>Upload PDF or TXT notes and turn them into quiz challenges.</p>
    </div>
</a>

                

            </div>

        </div>

        <div class="card mission">

            <div class="badge">DAILY MISSION</div>

            <h3>🎯 Knowledge Builder</h3>

            <p>
                Complete 3 challenges today, revise 10 weak concepts, and improve your typing speed by 5 WPM.
            </p>

            <a class="btn" href="/games/knowledge-rush">Start Mission →</a>

        </div>

    </div>

<div class="card" style="margin-top:24px;">
    <div class="section-title">
        <h2>🏅 Achievements</h2>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;">
        {"".join([
            f'''
            <div style="background:#171f38;border:1px solid #2a3356;border-radius:16px;padding:18px;transition:0.2s;">
                <div style="font-size:32px;margin-bottom:10px;">{a["icon"]}</div>
                <h3 style="margin-bottom:6px;">{a["title"]}</h3>
                <p style="color:#94a3b8;font-size:14px;line-height:1.5;">{a["description"]}</p>
            </div>
            '''
            for a in achievements
        ])}
    </div>
</div>

</div>

</body>
</html>
"""


@app.get("/health")
async def health_check():
    return {{
        "status": "healthy",
        "application": "StudyForge"
    }}
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel

from app.database import (
    init_db,
    create_user,
    authenticate_user,
    get_user,
    get_achievements,
    update_after_quiz,
    get_quiz_history,
    get_leaderboard,
)

from app.routes.games import router as games_router
from app.routes.notes import router as notes_router

app = FastAPI(
    title="StudyForge",
    description="Turn your notes into games. Turn games into knowledge.",
    version="1.0.0",
)

# Session middleware
app.add_middleware(SessionMiddleware, secret_key="studyforge-secret-key-change-this")

# Templates
templates = Jinja2Templates(directory="templates")

# Database
init_db()

# Routers
app.include_router(games_router)
app.include_router(notes_router)


# -----------------------------
# Helper
# -----------------------------

def require_login(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return get_user(user_id)


# -----------------------------
# Auth Routes
# -----------------------------

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request,
        "login.html",
        {
            "message": ""
        }
    )


@app.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    user = authenticate_user(username, password)

    if not user:
        return templates.TemplateResponse(
            request,
            "login.html",
            {
                "message": "Invalid username or password"
            }
        )

    request.session["user_id"] = user["id"]

    return RedirectResponse(url="/", status_code=303)


@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse(
        request,
        "signup.html",
        {
            "message": ""
        }
    )


@app.post("/signup")
async def signup(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    ok = create_user(username, password)

    if not ok:
        return templates.TemplateResponse(
            request,
            "signup.html",
            {
                "message": "Username already exists"
            }
        )

    return RedirectResponse(url="/login", status_code=303)


@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)


# -----------------------------
# Quiz API
# -----------------------------

class QuizSubmit(BaseModel):
    score: int
    total_questions: int


@app.post("/api/quiz/submit")
async def submit_quiz(request: Request, data: QuizSubmit):
    user = require_login(request)

    if not user:
        return JSONResponse({"error": "Not logged in"}, status_code=401)

    result = update_after_quiz(
        user["id"],
        data.score,
        data.total_questions
    )

    return JSONResponse(result)


@app.get("/api/quiz/history")
async def quiz_history(request: Request):
    user = require_login(request)

    if not user:
        return JSONResponse({"error": "Not logged in"}, status_code=401)

    return get_quiz_history(user["id"])


@app.get("/api/leaderboard")
async def leaderboard_api():
    return get_leaderboard()


# -----------------------------
# Dashboard
# -----------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    user = require_login(request)

    if not user:
        return RedirectResponse(url="/login", status_code=303)

    history = get_quiz_history(user["id"], 5)
    achievements = get_achievements(user["id"])
    leaderboard = get_leaderboard(5)

    level = user["xp"] // 500 + 1
    current_level_xp = user["xp"] % 500
    next_level_xp = 500
    progress_percent = (current_level_xp / next_level_xp) * 100

    leaderboard_html = "".join([
        f"""
        <div style='display:flex;justify-content:space-between;padding:12px 0;border-bottom:1px solid #202a45;'>
            <div>
                <strong>#{p['rank']} {p['name']}</strong>
                <div style='color:#94a3b8;font-size:12px;'>Level {p['level']}</div>
            </div>
            <div style='color:#25d0ff;font-weight:700;'>{p['xp']} XP</div>
        </div>
        """
        for p in leaderboard
    ])

    history_html = "".join([
        f"""
        <div style='background:#171f38;border:1px solid #2a3356;border-radius:14px;padding:16px;display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;'>
            <div>
                <div style='font-weight:700;'>Quiz Score: {h['score']}/{h['total_questions']}</div>
                <div style='color:#94a3b8;font-size:13px;'>{h['created_at']}</div>
            </div>
            <div style='color:#25d0ff;font-weight:800;'>+{h['xp_earned']} XP</div>
        </div>
        """
        for h in history
    ]) or "<p style='color:#94a3b8;'>No quizzes completed yet.</p>"

    achievements_html = "".join([
        f"""
        <div style='background:#171f38;border:1px solid #2a3356;border-radius:16px;padding:18px;'>
            <div style='font-size:32px;margin-bottom:10px;'>{a['icon']}</div>
            <h3 style='margin-bottom:6px;'>{a['title']}</h3>
            <p style='color:#94a3b8;font-size:14px;'>{a['description']}</p>
        </div>
        """
        for a in achievements
    ]) or "<p style='color:#94a3b8;'>No achievements yet.</p>"

    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset='UTF-8'>
    <meta name='viewport' content='width=device-width, initial-scale=1.0'>
    <title>StudyForge Dashboard</title>

    <style>
        body {{
            margin:0;
            font-family:Arial,sans-serif;
            background:#0b1020;
            color:white;
        }}

        .container {{
            max-width:1100px;
            margin:auto;
            padding:40px 20px;
        }}

        .topbar {{
            display:flex;
            justify-content:space-between;
            align-items:center;
            margin-bottom:30px;
        }}

        .logout {{
            background:#171f38;
            border:1px solid #2a3356;
            color:white;
            text-decoration:none;
            padding:10px 16px;
            border-radius:10px;
        }}

        .card {{
            background:#11182d;
            border:1px solid #202a45;
            border-radius:18px;
            padding:24px;
        }}

        .stats {{
            display:grid;
            grid-template-columns:repeat(4,1fr);
            gap:20px;
            margin:24px 0;
        }}

        .main {{
            display:grid;
            grid-template-columns:2fr 1fr;
            gap:24px;
        }}

        .game-grid {{
            display:grid;
            grid-template-columns:repeat(2,1fr);
            gap:16px;
        }}

        .game {{
            background:#171f38;
            border:1px solid #2a3356;
            border-radius:16px;
            padding:20px;
        }}

        .game a {{
            color:white;
            text-decoration:none;
        }}

        .progress {{
            height:10px;
            background:#252e48;
            border-radius:999px;
            overflow:hidden;
            margin-top:16px;
        }}

        .bar {{
            height:100%;
            width:{progress_percent}%;
            background:linear-gradient(90deg,#7c5cff,#25d0ff);
        }}

        @media (max-width:900px) {{
            .stats {{
                grid-template-columns:repeat(2,1fr);
            }}

            .main {{
                grid-template-columns:1fr;
            }}

            .game-grid {{
                grid-template-columns:1fr;
            }}
        }}
    </style>
</head>

<body>

<div class='container'>

    <div class='topbar'>
        <div>
            <h1>🚀 Welcome, {user['username']}</h1>
            <p style='color:#94a3b8;'>Turn your notes into games. Turn games into knowledge.</p>
        </div>

        <a class='logout' href='/logout'>Logout</a>
    </div>

    <div class='card'>
        <div style='display:flex;justify-content:space-between;align-items:center;'>
            <div>
                <div style='background:#30295d;color:#b9a8ff;padding:6px 12px;border-radius:999px;display:inline-block;font-size:12px;font-weight:700;'>
                    🎖️ Level {level} Scholar
                </div>

                <h2 style='margin-top:12px;'>Knowledge Progress</h2>
                <p style='color:#94a3b8;'>{current_level_xp} / {next_level_xp} XP</p>
            </div>

            <div style='text-align:right;'>
                <div style='font-size:36px;font-weight:800;'>{level}</div>
                <div style='color:#94a3b8;'>{next_level_xp - current_level_xp} XP left</div>
            </div>
        </div>

        <div class='progress'>
            <div class='bar'></div>
        </div>
    </div>

    <div class='stats'>
        <div class='card'>
            <div style='font-size:28px;'>🔥</div>
            <div style='color:#94a3b8;'>Streak</div>
            <div style='font-size:30px;font-weight:800;'>{user['streak']}</div>
        </div>

        <div class='card'>
            <div style='font-size:28px;'>⚡</div>
            <div style='color:#94a3b8;'>Total XP</div>
            <div style='font-size:30px;font-weight:800;'>{user['xp']}</div>
        </div>

        <div class='card'>
            <div style='font-size:28px;'>🏆</div>
            <div style='color:#94a3b8;'>Best Score</div>
            <div style='font-size:30px;font-weight:800;'>{user['best_score']}</div>
        </div>

        <div class='card'>
            <div style='font-size:28px;'>🎮</div>
            <div style='color:#94a3b8;'>Games Played</div>
            <div style='font-size:30px;font-weight:800;'>{user['games_played']}</div>
        </div>
    </div>

    <div class='main'>

        <div class='card'>
            <h2>🎮 Quick Games</h2>

            <div class='game-grid' style='margin-top:20px;'>

                <div class='game'>
                    <a href='/games/knowledge-rush'>
                        <h3>⚡ Knowledge Rush</h3>
                        <p style='color:#94a3b8;'>Fast questions and combo XP.</p>
                    </a>
                </div>

                <div class='game'>
                    <a href='/notes/upload'>
                        <h3>📝 Study Notes</h3>
                        <p style='color:#94a3b8;'>Upload TXT notes and generate quizzes.</p>
                    </a>
                </div>

            </div>
        </div>

        <div class='card'>
            <h2>🏆 Leaderboard</h2>
            <div style='margin-top:16px;'>
                {leaderboard_html}
            </div>
        </div>

    </div>

    <div class='card' style='margin-top:24px;'>
        <h2>🏅 Achievements</h2>

        <div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:20px;'>
            {achievements_html}
        </div>
    </div>

    <div class='card' style='margin-top:24px;'>
        <h2>📊 Recent Quiz History</h2>

        <div style='margin-top:20px;'>
            {history_html}
        </div>
    </div>

</div>

</body>
</html>
"""


# -----------------------------
# Health
# -----------------------------

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "app": "StudyForge"
    }
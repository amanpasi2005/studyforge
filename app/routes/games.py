from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from app.database import get_player, update_after_game

router = APIRouter()


@router.get("/games", response_class=HTMLResponse)
async def game_hub():
    return """
    <!DOCTYPE html>
    <html lang="en">

    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <title>StudyForge — Game Hub</title>

        <style>
            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }

            body {
                font-family: Arial, sans-serif;
                background: #0b1020;
                color: white;
                min-height: 100vh;
                padding: 40px;
            }

            .container {
                max-width: 1200px;
                margin: auto;
            }

            .back {
                color: #9b8cff;
                text-decoration: none;
                display: inline-block;
                margin-bottom: 30px;
            }

            h1 {
                font-size: 40px;
                margin-bottom: 10px;
            }

            .subtitle {
                color: #8993ad;
                margin-bottom: 40px;
            }

            .games {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 20px;
            }

            .game-card {
                background: #11182d;
                border: 1px solid #202a45;
                border-radius: 18px;
                padding: 28px;
                transition: 0.2s;
            }

            .game-card:hover {
                transform: translateY(-5px);
                border-color: #725cff;
            }

            .icon {
                font-size: 45px;
                margin-bottom: 18px;
            }

            h2 {
                margin-bottom: 10px;
            }

            p {
                color: #8993ad;
                line-height: 1.6;
                margin-bottom: 20px;
            }

            button {
                width: 100%;
                padding: 12px;
                border: none;
                border-radius: 10px;
                background: #7c5cff;
                color: white;
                font-weight: bold;
                cursor: pointer;
            }

            button:hover {
                background: #6950e8;
            }

            @media (max-width: 900px) {
                .games {
                    grid-template-columns: repeat(2, 1fr);
                }
            }

            @media (max-width: 600px) {
                body {
                    padding: 20px;
                }

                .games {
                    grid-template-columns: 1fr;
                }

                h1 {
                    font-size: 30px;
                }
            }
        </style>
    </head>

    <body>

        <div class="container">

            <a class="back" href="/">← Back to Dashboard</a>

            <h1>🎮 Game Hub</h1>

            <p class="subtitle">
                Turn your study material into interactive challenges.
            </p>

            <div class="games">

                <div class="game-card">
                    <div class="icon">⚡</div>
                    <h2>Knowledge Rush</h2>
                    <p>
                        Answer questions quickly and build powerful XP combos.
                    </p>

                    <a href="/games/knowledge-rush"> <button>Start Game</button> </a>
                </div>

                <div class="game-card">
                    <div class="icon">🔤</div>
                    <h2>Word Forge</h2>
                    <p>
                        Master vocabulary through words, meanings and challenges.
                    </p>
                    <button>Start Game</button>
                </div>

                <div class="game-card">
                    <div class="icon">🧠</div>
                    <h2>Memory Matrix</h2>
                    <p>
                        Match concepts, definitions and formulas from your notes.
                    </p>
                    <button>Start Game</button>
                </div>

                <div class="game-card">
                    <div class="icon">⌨️</div>
                    <h2>Typing Lab</h2>
                    <p>
                        Improve your typing speed using study-related content.
                    </p>
                    <button>Start Game</button>
                </div>

                <div class="game-card">
                    <div class="icon">🧑‍🏫</div>
                    <h2>Fix the Teacher</h2>
                    <p>
                        Find mistakes in intentionally incorrect statements.
                    </p>
                    <button>Start Game</button>
                </div>

                <div class="game-card">
                    <div class="icon">🐉</div>
                    <h2>Boss Battle</h2>
                    <p>
                        Defeat a subject boss by answering questions correctly.
                    </p>
                    <button>Start Game</button>
                </div>

            </div>

        </div>

    </body>

    </html>
    """

@router.post("/api/save-score")
async def save_score(request: Request):
    data = await request.json()
    score = int(data.get("score", 0))

    update_after_game(score)

    player = get_player()

    return JSONResponse(player)


@router.get("/games/knowledge-rush", response_class=HTMLResponse)
async def knowledge_rush():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>StudyForge — Knowledge Rush</title>

    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #0b1020;
            color: white;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .game {
            width: 700px;
            max-width: 92%;
            background: #11182d;
            border: 1px solid #202a45;
            border-radius: 24px;
            padding: 40px;
        }

        .top {
            display: flex;
            justify-content: space-between;
            color: #9b8cff;
            margin-bottom: 24px;
            font-weight: bold;
        }

        h1 {
            margin-bottom: 28px;
            font-size: 34px;
        }

        .question {
            font-size: 24px;
            line-height: 1.5;
            margin-bottom: 28px;
        }

        .options {
            display: grid;
            gap: 14px;
        }

        .option {
            padding: 16px;
            border-radius: 14px;
            border: 1px solid #2d3656;
            background: #151e36;
            color: white;
            cursor: pointer;
            font-size: 17px;
            transition: 0.2s;
        }

        .option:hover {
            border-color: #7c5cff;
            transform: translateY(-2px);
        }

        .correct {
            background: #123524 !important;
            border-color: #22c55e !important;
        }

        .wrong {
            background: #3a1515 !important;
            border-color: #ef4444 !important;
        }

        .bottom {
            display: flex;
            justify-content: space-between;
            margin-top: 28px;
            color: #aab3cf;
            font-weight: bold;
        }

        .back {
            display: inline-block;
            margin-top: 24px;
            color: #9b8cff;
            text-decoration: none;
        }

        .result {
            text-align: center;
            padding: 30px 10px;
        }

        .result h2 {
            font-size: 42px;
            margin-bottom: 14px;
        }

        .result p {
            color: #aab3cf;
            font-size: 18px;
            margin-bottom: 24px;
        }

        .play-again {
            padding: 14px 22px;
            border: none;
            border-radius: 12px;
            background: #7c5cff;
            color: white;
            font-weight: bold;
            cursor: pointer;
        }

        .play-again:hover {
            background: #6b4dff;
        }
    </style>
</head>
<body>

<div class="game">

    <div class="top">
        <span>⚡ Knowledge Rush</span>
        <span id="progress">Question 1 / 5</span>
    </div>

    <div id="gameArea">
        <h1>Test your knowledge!</h1>

        <div class="question" id="question">
            Loading question...
        </div>

        <div class="options" id="options"></div>

        <div class="bottom">
            <span id="score">🏆 Score: 0</span>
            <span id="xp">⚡ XP: 1240</span>
        </div>
    </div>

    <a class="back" href="/games">← Back to Game Hub</a>

</div>

<script>
const questions = [
    {
        q: "Which language is primarily used with FastAPI?",
        options: ["Java", "Python", "C++", "PHP"],
        answer: 1
    },
    {
        q: "Which HTML tag is used for a hyperlink?",
        options: ["<link>", "<a>", "<href>", "<url>"],
        answer: 1
    },
    {
        q: "What does CSS stand for?",
        options: [
            "Computer Style Sheets",
            "Creative Style System",
            "Cascading Style Sheets",
            "Colorful Style Sheets"
        ],
        answer: 2
    },
    {
        q: "Which keyword defines a function in Python?",
        options: ["function", "define", "def", "func"],
        answer: 2
    },
    {
        q: "Which database is commonly used with FastAPI?",
        options: ["MongoDB", "MySQL", "PostgreSQL", "All of these"],
        answer: 3
    }
];

let current = 0;
let score = 0;
let xp = 1240;

function loadQuestion() {
    const q = questions[current];

    document.getElementById("progress").innerText =
        `Question ${current + 1} / ${questions.length}`;

    document.getElementById("question").innerText = q.q;

    const optionsDiv = document.getElementById("options");
    optionsDiv.innerHTML = "";

    q.options.forEach((option, index) => {
        const btn = document.createElement("button");
        btn.className = "option";
        btn.innerText = String.fromCharCode(65 + index) + ". " + option;
        btn.onclick = () => selectAnswer(index, btn);
        optionsDiv.appendChild(btn);
    });
}

function selectAnswer(index, button) {
    const q = questions[current];
    const buttons = document.querySelectorAll(".option");

    buttons.forEach(b => b.disabled = true);

    if (index === q.answer) {
        button.classList.add("correct");
        score++;
        xp += 50;
    } else {
        button.classList.add("wrong");
        buttons[q.answer].classList.add("correct");
    }

    document.getElementById("score").innerText = `🏆 Score: ${score}`;
    document.getElementById("xp").innerText = `⚡ XP: ${xp}`;

    setTimeout(() => {
        current++;

        if (current < questions.length) {
            loadQuestion();
        } else {
            showResult();
        }
    }, 1200);
}

async function showResult() {
    const response = await fetch('/api/save-score', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ score })
    });

    const player = await response.json();

    document.getElementById('gameArea').innerHTML = `
        <div class="result">
            <h2>🎉 Great Job!</h2>
            <p>You scored ${score} out of ${questions.length}.</p>
            <p>You earned <strong>+${score * 50} XP</strong>.</p>

            <div style="margin:25px 0; color:#cbd5e1;">
                <p>⚡ Total XP: <strong>${player.xp}</strong></p>
                <p>🏆 Best Score: <strong>${player.best_score}</strong></p>
                <p>🔥 Streak: <strong>${player.streak}</strong></p>
                <p>🎮 Games Played: <strong>${player.games_played}</strong></p>
            </div>

            <button class="play-again" onclick="location.reload()">
                🔄 Play Again
            </button>
        </div>
    `;
}

loadQuestion();
</script>

</body>
</html>
"""
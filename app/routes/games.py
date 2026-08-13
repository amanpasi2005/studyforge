from fastapi import APIRouter
from fastapi.responses import HTMLResponse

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
            body{
                font-family:Arial,sans-serif;
                background:#0b1020;
                color:white;
                padding:40px;
            }
            .container{
                max-width:900px;
                margin:auto;
            }
            .card{
                background:#11182d;
                border:1px solid #202a45;
                border-radius:18px;
                padding:28px;
            }
            a{
                text-decoration:none;
            }
            button{
                width:100%;
                padding:14px;
                border:none;
                border-radius:12px;
                background:#7c5cff;
                color:white;
                font-weight:bold;
                cursor:pointer;
                margin-top:16px;
            }
            button:hover{
                background:#6950e8;
            }
        </style>
    </head>
    <body>

    <div class="container">
        <a href="/" style="color:#9b8cff;">← Back to Dashboard</a>

        <h1>🎮 Game Hub</h1>
        <p style="color:#94a3b8;">Turn your study material into interactive challenges.</p>

        <div class="card">
            <h2>⚡ Knowledge Rush</h2>
            <p style="color:#94a3b8;">
                Answer questions quickly and earn XP automatically.
            </p>

            <a href="/games/knowledge-rush">
                <button>Start Game</button>
            </a>
        </div>
    </div>

    </body>
    </html>
    """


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
        body{
            margin:0;
            font-family:Arial,sans-serif;
            background:#0b1020;
            color:white;
            min-height:100vh;
            display:flex;
            align-items:center;
            justify-content:center;
        }

        .game{
            width:700px;
            max-width:92%;
            background:#11182d;
            border:1px solid #202a45;
            border-radius:24px;
            padding:40px;
        }

        .top{
            display:flex;
            justify-content:space-between;
            color:#9b8cff;
            margin-bottom:24px;
            font-weight:bold;
        }

        h1{
            margin-bottom:28px;
            font-size:34px;
        }

        .question{
            font-size:24px;
            line-height:1.5;
            margin-bottom:28px;
        }

        .options{
            display:grid;
            gap:14px;
        }

        .option{
            padding:16px;
            border-radius:14px;
            border:1px solid #2d3656;
            background:#151e36;
            color:white;
            cursor:pointer;
            font-size:17px;
            transition:0.2s;
        }

        .option:hover{
            border-color:#7c5cff;
            transform:translateY(-2px);
        }

        .correct{
            background:#123524 !important;
            border-color:#22c55e !important;
        }

        .wrong{
            background:#3a1515 !important;
            border-color:#ef4444 !important;
        }

        .bottom{
            display:flex;
            justify-content:space-between;
            margin-top:28px;
            color:#aab3cf;
            font-weight:bold;
        }

        .back{
            display:inline-block;
            margin-top:24px;
            color:#9b8cff;
            text-decoration:none;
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
    } else {
        button.classList.add("wrong");
        buttons[q.answer].classList.add("correct");
    }

    document.getElementById("score").innerText = `🏆 Score: ${score}`;

    setTimeout(() => {
        current++;

        if (current < questions.length) {
            loadQuestion();
        } else {
            finishQuiz();
        }
    }, 1200);
}

async function finishQuiz() {
    const response = await fetch('/api/quiz/submit', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            score: score,
            total_questions: questions.length
        })
    });

    const result = await response.json();

    document.getElementById('gameArea').innerHTML = `
        <div style="text-align:center;padding:30px 10px;">
            <h2 style="font-size:42px;margin-bottom:14px;">🎉 Great Job!</h2>

            <p style="color:#aab3cf;font-size:18px;margin-bottom:24px;">
                You scored ${result.score} out of ${result.total}.
            </p>

            <div style="margin:25px 0;color:#cbd5e1;font-size:18px;line-height:1.8;">
                <p>⚡ XP Earned: <strong>+${result.xp_earned}</strong></p>
                <p>🏆 Total XP: <strong>${result.total_xp}</strong></p>
                <p>🎖️ Level: <strong>${result.level}</strong></p>
            </div>

            <button onclick="window.location.href='/'"
                style="padding:14px 22px;border:none;border-radius:12px;background:#7c5cff;color:white;font-weight:bold;cursor:pointer;">
                🚀 Back to Dashboard
            </button>
        </div>
    `;
}

loadQuestion();
</script>

</body>
</html>
"""
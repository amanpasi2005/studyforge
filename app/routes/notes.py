from fastapi import APIRouter, UploadFile, File
from fastapi.responses import HTMLResponse
from pypdf import PdfReader
import io
import random

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/upload", response_class=HTMLResponse)
async def upload_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Upload Notes</title>
        <style>
            body{
                background:#0b1020;
                color:white;
                font-family:Arial;
                display:flex;
                justify-content:center;
                align-items:center;
                height:100vh;
                margin:0;
            }

            .card{
                background:#11182d;
                border:1px solid #202a45;
                padding:40px;
                border-radius:20px;
                width:420px;
                text-align:center;
            }

            .upload{
                border:2px dashed #7c5cff;
                padding:40px 20px;
                border-radius:16px;
                margin:24px 0;
            }

            button{
                background:#7c5cff;
                color:white;
                border:none;
                padding:14px 22px;
                border-radius:12px;
                font-weight:bold;
                cursor:pointer;
            }

            button:hover{
                background:#6b4cff;
            }

            a{
                color:#9b8cff;
                text-decoration:none;
            }
        </style>
    </head>

    <body>
        <div class="card">
            <h1>📝 Upload Notes</h1>
            <p>Upload your study notes and generate a smart learning quiz.</p>

            <form action="/notes/upload" method="post" enctype="multipart/form-data">
                <div class="upload">
                    <input type="file" name="file" accept=".txt,.pdf" required>
                </div>

                <button type="submit">Generate Quiz →</button>
            </form>

            <div style="margin-top:20px;">
                <a href="/">← Back to Dashboard</a>
            </div>
        </div>
    </body>
    </html>
    """


@router.post("/upload", response_class=HTMLResponse)
async def upload_notes(file: UploadFile = File(...)):
    content = await file.read()

    # Detect file type
    if file.filename.lower().endswith(".pdf"):
        pdf = PdfReader(io.BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    else:
        text = content.decode("utf-8", errors="ignore")

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    questions = []

    dummy_options = [
        "A web framework",
        "A database",
        "A programming language",
        "An operating system",
        "A browser",
        "A network protocol"
    ]

    for line in lines:

        if " is " in line:
            parts = line.split(" is ", 1)
            question_text = f"What is {parts[0]}?"

        elif " are " in line:
            parts = line.split(" are ", 1)
            question_text = f"What are {parts[0]}?"

        else:
            continue

        answer = parts[1].replace(".", "").strip()

        wrong = random.sample(
            [o for o in dummy_options if o != answer],
            3
        )

        options = wrong + [answer]
        random.shuffle(options)

        questions.append({
            "question": question_text,
            "answer": answer,
            "options": options
        })

    if not questions:
        return "<h2 style='color:white;background:#0b1020;padding:40px;font-family:Arial;'>Could not generate questions from these notes.</h2>"

    random.shuffle(questions)
    questions = questions[:5]

    html_questions = ""

    for i, q in enumerate(questions, 1):

        options_html = ""

        for option in q["options"]:
            options_html += f'''
            <button class="option-btn"
                    onclick="checkAnswer(this, `{q["answer"]}`, `{option}`)">
                {option}
            </button>
            '''

        html_questions += f'''
        <div class="question-card">
            <h3>Question {i}</h3>
            <p class="question">{q["question"]}</p>

            <div class="options">
                {options_html}
            </div>

            <div class="hint-box" style="display:none;"></div>
        </div>
        '''

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Generated Quiz</title>
        <style>
            body {{
                background:#0b1020;
                color:white;
                font-family:Arial;
                padding:40px 20px;
                margin:0;
            }}

            .container {{
                max-width:800px;
                margin:0 auto;
            }}

            .question-card {{
                background:#171f38;
                border:1px solid #2a3356;
                border-radius:16px;
                padding:24px;
                margin-bottom:24px;
            }}

            .question {{
                font-size:20px;
                margin:14px 0 20px 0;
                line-height:1.5;
            }}

            .options {{
                display:flex;
                flex-direction:column;
                gap:12px;
            }}

            .option-btn {{
                background:#11182d;
                border:1px solid #2a3356;
                color:white;
                padding:16px;
                border-radius:12px;
                cursor:pointer;
                text-align:left;
                transition:0.2s;
                font-size:15px;
            }}

            .option-btn:hover {{
                border-color:#7c5cff;
                transform:translateY(-1px);
            }}

            .score-box {{
                background:#11182d;
                border:1px solid #2a3356;
                padding:14px 18px;
                border-radius:12px;
                display:inline-block;
                margin:18px 0 26px 0;
                font-weight:bold;
            }}

            .hint-box {{
                margin-top:14px;
                padding:12px;
                border-radius:10px;
                background:#1e293b;
                border:1px solid #334155;
                color:#cbd5e1;
            }}
        </style>
    </head>

    <body>
        <div class="container">

            <h1 style="margin-bottom:10px;">🧠 Smart Learning Quiz</h1>

            <div class="score-box">
                Score: <span id="score">0/{len(questions)}</span>
            </div>

            {html_questions}

        </div>

        <script>
        let score = 0;
        let currentQuestion = 0;
        const totalQuestions = {len(questions)};

        function getHint(correct) {{
            const words = correct.split(" ");

            if (words.length === 1) {{
                return `💡 Hint: starts with '${{words[0][0].toUpperCase()}}'`;
            }}

            const initials = words.map(w => w[0].toUpperCase()).join(" ");
            return `💡 Hint: starts with ${{initials}}`;
        }}

        function checkAnswer(button, correct, selected) {{

            const card = button.closest('.question-card');
            const options = card.querySelectorAll('.option-btn');
            const hintBox = card.querySelector('.hint-box');

            const cards = document.querySelectorAll('.question-card');
            const thisIndex = Array.from(cards).indexOf(card);

            if (thisIndex !== currentQuestion) return;

            if (selected === correct) {{

                button.style.background = '#16a34a';
                button.style.color = 'white';

                options.forEach(btn => btn.disabled = true);

                score++;
                document.getElementById('score').textContent =
                    `${{score}}/${{totalQuestions}}`;

                hintBox.style.display = 'none';

                setTimeout(async () => {{

                    currentQuestion++;

                    if (currentQuestion < totalQuestions) {{

                        cards[currentQuestion].scrollIntoView({{
                            behavior: 'smooth',
                            block: 'center'
                        }});

                    }} else {{

                        const response = await fetch('/api/quiz/submit', {{
                            method: 'POST',
                            headers: {{
                                'Content-Type': 'application/json'
                            }},
                            body: JSON.stringify({{
                                score: score,
                                total_questions: totalQuestions
                            }})
                        }});

                        const result = await response.json();

                        alert(
                            `🎉 Quiz Complete!\n\n` +
                            `Score: ${{result.score}}/${{result.total}}\n` +
                            `XP Earned: +${{result.xp_earned}}\n` +
                            `Total XP: ${{result.total_xp}}\n` +
                            `Level: ${{result.level}}`
                        );

                        window.location.href = '/';
                    }}

                }}, 900);

            }} else {{

                button.style.background = '#dc2626';
                button.style.color = 'white';
                button.disabled = true;

                hintBox.textContent = getHint(correct);
                hintBox.style.display = 'block';
            }}
        }}
        </script>

    </body>
    </html>
    """
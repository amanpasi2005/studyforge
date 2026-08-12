from fastapi import APIRouter, UploadFile, File
from fastapi.responses import HTMLResponse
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
            a{
                color:#9b8cff;
                text-decoration:none;
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>📝 Upload Notes</h1>
            <p>Upload your study notes and generate quiz questions automatically.</p>

            <form action="/notes/upload" method="post" enctype="multipart/form-data">
                <div class="upload">
                    <input type="file" name="file" accept=".txt" required>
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
    text = content.decode("utf-8")

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    questions = []

    for line in lines:
        if " is " in line:
            parts = line.split(" is ", 1)
            answer = parts[1].replace(".", "").strip()

            questions.append({
                "question": f"What is {parts[0]}?",
                "answer": answer
            })

    if not questions:
        return "<h2 style='color:white;background:#0b1020;padding:40px;font-family:Arial;'>Could not generate questions from these notes.</h2>"

    random.shuffle(questions)

    html_questions = ""

    for i, q in enumerate(questions[:5], 1):
        html_questions += f"""
        <div style='background:#171f38;border:1px solid #2a3356;border-radius:16px;padding:20px;margin-bottom:16px;'>
            <h3 style='margin-bottom:12px;'>Question {i}</h3>
            <p style='font-size:18px;margin-bottom:14px;'>{q['question']}</p>
            <div style='background:#11182d;padding:12px;border-radius:10px;color:#25d0ff;font-weight:bold;'>
                Answer: {q['answer']}
            </div>
        </div>
        """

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
            }}
            .container {{
                max-width:800px;
                margin:0 auto;
            }}
            .btn {{
                display:inline-block;
                background:#7c5cff;
                color:white;
                text-decoration:none;
                padding:14px 20px;
                border-radius:12px;
                font-weight:bold;
                margin-top:20px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 style="margin-bottom:24px;">🧠 Quiz Generated from Your Notes</h1>
            {html_questions}
            <a class="btn" href="/notes/upload">Upload Another File</a>
        </div>
    </body>
    </html>
    """
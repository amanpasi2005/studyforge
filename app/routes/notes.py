from fastapi import APIRouter, UploadFile, File
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/upload", response_class=HTMLResponse)
async def upload_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Upload Notes</title>
        <style>
            body {
                background: #0b1020;
                color: white;
                font-family: Arial, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
            }

            .card {
                background: #11182d;
                border: 1px solid #202a45;
                border-radius: 24px;
                padding: 40px;
                width: 420px;
                text-align: center;
            }

            .upload-box {
                border: 2px dashed #7c5cff;
                border-radius: 18px;
                padding: 40px 20px;
                margin: 24px 0;
                color: #94a3b8;
            }

            button {
                background: #7c5cff;
                color: white;
                border: none;
                padding: 14px 22px;
                border-radius: 12px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
            }

            button:hover {
                background: #6b4cff;
            }

            a {
                color: #9b8cff;
                text-decoration: none;
                display: block;
                margin-top: 20px;
            }
        </style>
    </head>

    <body>

        <div class="card">

            <h1>📄 Upload Notes</h1>
            <p>Upload your study notes and generate quiz questions automatically.</p>

            <form action="/notes/upload" method="post" enctype="multipart/form-data">

                <div class="upload-box">
                    <input type="file" name="file" accept=".txt,.pdf" required>
                </div>

                <button type="submit">Generate Quiz →</button>

            </form>

            <a href="/">← Back to Dashboard</a>

        </div>

    </body>
    </html>
    """


@router.post("/upload", response_class=HTMLResponse)
async def upload_notes(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8", errors="ignore")

    preview = text[:500] if text else "No text found."

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Notes Uploaded</title>
        <style>
            body {{
                background: #0b1020;
                color: white;
                font-family: Arial, sans-serif;
                padding: 40px;
            }}

            .card {{
                background: #11182d;
                border: 1px solid #202a45;
                border-radius: 24px;
                padding: 32px;
                max-width: 800px;
                margin: auto;
            }}

            pre {{
                white-space: pre-wrap;
                background: #171f38;
                padding: 20px;
                border-radius: 16px;
                color: #dbe4ff;
            }}

            a {{
                color: #9b8cff;
                text-decoration: none;
            }}
        </style>
    </head>

    <body>

        <div class="card">

            <h1>✅ Notes Uploaded</h1>
            <p><strong>File:</strong> {file.filename}</p>

            <h3>Preview</h3>
            <pre>{preview}</pre>

            <p><a href="/notes/upload">Upload another file</a></p>
            <p><a href="/">← Back to Dashboard</a></p>

        </div>

    </body>
    </html>
    """
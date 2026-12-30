# TaskFlow — Smart Task Management Application

Full-stack task manager covering all four phases: responsive task dashboard, validated CRUD APIs, persistent Users/Tasks database tables, and secure per-user authentication.

## Stack
- Frontend: HTML, CSS, vanilla JavaScript
- Backend: Python Flask JSON APIs
- Database: SQLite
- Authentication: Werkzeug password hashing + server-side session cookies

This uses equivalent lightweight technologies instead of the preferred React/Node/Supabase stack, so no external service credentials are needed for the practice build.

## Run on Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8000

## Phase mapping
1. **Frontend:** responsive white dashboard, task form, task list, priority/status, create/edit/delete.
2. **Backend:** GET/POST/PUT/DELETE task APIs, status/priority updates, input validation.
3. **Database:** `users` and `tasks` tables; persistent task details and deadlines.
4. **Authentication:** register/login/logout, protected task endpoints, server-enforced task ownership.

## Deploy
This Flask app can be deployed as one web service on Render. Build command: `pip install -r requirements.txt`; start command: `gunicorn app:app`. Set a strong `SECRET_KEY` and `DATABASE_PATH` to a writable persistent-disk path. Attach a persistent disk for SQLite; without one, hosted filesystem changes may be lost on restart. For production scale, use managed PostgreSQL.

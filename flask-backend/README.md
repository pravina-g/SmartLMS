# Smart LMS: Flask backend

Python Flask backend for the Smart LMS, migrated from Java Spring Boot.
It uses the same MySQL database (`smart_lms`) and the same frontend.

**Stack:** Python 3, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS,
MySQL 8 (PyMySQL), Werkzeug password hashing (old Spring BCrypt hashes still work).

## Run it every time (2 PowerShell windows)

**Window 1: backend (port 5000)**
```powershell
cd C:\Projects\SmartLMS\flask-backend
.\venv\Scripts\Activate.ps1
python run.py
```

**Window 2: frontend (port 5500)**
```powershell
cd C:\Projects\SmartLMS\frontend
python -m http.server 5500 --bind 127.0.0.1
```

Open **http://localhost:5500/index.html** (use `localhost`, not `127.0.0.1`,
because CORS allows exactly `http://localhost:5500`).
Stop either server with Ctrl+C.

## First-time setup

```powershell
cd C:\Projects\SmartLMS\flask-backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

In `.env` set `DB_USER`, `DB_PASSWORD` and a random `JWT_SECRET_KEY`:
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```
Never share or commit `.env`.

## API (all paths start with /api, all need a login token except register/login)

| Area | Endpoints |
|---|---|
| Auth | `POST /users/register`, `POST /users/login`, `POST /users/logout` |
| Courses | `GET /courses`, `GET /courses/{id}`, `POST /courses`*, `DELETE /courses/{id}`* |
| Modules | `GET /modules/course/{courseId}`, `GET /modules/{id}`, `POST /modules`*, `DELETE /modules/{id}`* |
| Lessons | `GET /lessons/module/{moduleId}`, `GET /lessons/{id}`, `POST /lessons`*, `DELETE /lessons/{id}`* |
| Topics | `GET /topics/lesson/{lessonId}`, `GET /topics/{id}`, `POST /topics`*, `DELETE /topics/{id}`* |
| Quizzes | `GET /quizzes`, `GET /quizzes/course/{courseId}`, `GET /quizzes/{id}`, `POST /quizzes`*, `DELETE /quizzes/{id}`* |
| Questions | `GET /questions/quiz/{quizId}`, `GET /questions/{id}`, `POST /questions`*, `DELETE /questions/{id}`* |
| Options | `GET /options/question/{questionId}`, `GET /options/{id}`, `POST /options`*, `DELETE /options/{id}`* |
| Quiz submit | `POST /quiz-submissions` (STUDENT), `POST /quizzes/{id}/submit` (STUDENT) |
| Performance | `GET /topic-performance` |
| Recommendations | `GET /recommendations` (STUDENT), `POST /recommendations/generate` (STUDENT) |
| Enrollments | `GET /enrollments`, `POST /enrollments`, `DELETE /enrollments/course/{courseId}` (all STUDENT) |
| Test routes | `GET /test`, `GET /roles/student`, `/roles/instructor`, `/roles/admin` |

\* INSTRUCTOR or ADMIN only. Errors are JSON: `{"message": "..."}`.

## How scoring works (same as the Java app)

- Score = marks of the correct answers. Percentage = score x 100 / total marks, 2 decimals.
- A quiz is passed when percentage >= the quiz's `pass_percentage`.
- Topic performance adds up over all attempts: below 50% is `WEAK`, otherwise `GOOD`.
- A `WEAK` topic gets a recommendation for its lesson. At 50% or more it is marked completed.
- Recommendations are refreshed after every quiz submission.

## Things to know

- Tables are never created or changed by Flask (there is no `create_all`).
- Enrolling in a course is optional. Quizzes work without it, so existing students are not affected. The dashboard shows every course   and marks the ones you enrolled in.
- Logout blocks the token in memory only, so the list is cleared when the server restarts.
- `UPGRADE_OLD_HASHES` in `app/services/auth_service.py` is `False`: old Spring
  BCrypt passwords stay as they are. Set it to `True` to convert each student's
  hash to Werkzeug format at their next login (after that the Java app can no
  longer log them in).
- `run.py` starts Flask in debug mode. That is for development only.

## Helper scripts (read the database; only the last two write)

| Script | What it does |
|---|---|
| `python check_db.py` | Connects and prints row counts of the main tables |
| `python check_models.py` | Checks every model column exists in MySQL |
| `python test_submit.py good` / `weak` | Submits a test quiz as `teststudent@example.com` |
| `python cleanup_test_user.py` | Deletes that test user and its rows (asks for `yes`) |

## Structure

```text
flask-backend/
  app/
    __init__.py        creates the app, CORS, JWT, routes
    config.py          settings from .env
    extensions.py      db, jwt, cors
    models/            one file per table group
    routes/            auth, course, content, quiz, submission, performance, recommendation, enrollment
    services/          auth_service, quiz_service, recommendation_service
    utils/             validators, decorators, helpers
  run.py
  requirements.txt
  .env.example
```
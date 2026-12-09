from sqlalchemy import text

from app import create_app
from app.extensions import db

TABLES = [
    "users", "roles", "user_roles", "courses", "course_modules", "lessons",
    "topics", "quizzes", "questions", "question_options", "question_topics",
    "quiz_attempts", "quiz_answers", "student_topic_performance",
    "recommendations", "enrollments",
]

app = create_app()
with app.app_context():
    print("Connected to database:",
          db.session.execute(text("SELECT DATABASE()")).scalar())
    for table in TABLES:
        count = db.session.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar()
        print(f"{table:28} {count} rows")
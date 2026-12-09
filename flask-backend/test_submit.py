import json
import sys
import urllib.error
import urllib.request

from sqlalchemy import text

from app import create_app
from app.extensions import db
from app.models import Question, QuestionOption

BASE = "http://127.0.0.1:5000/api"
EMAIL = "teststudent@example.com"
PASSWORD = "Test@12345"
QUIZ_ID = 1
TABLES = ["quiz_attempts", "quiz_answers", "student_topic_performance",
          "recommendations", "users"]

app = create_app()


def call(path, method="GET", body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method)
    request.add_header("Content-Type", "application/json")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or b"{}")


def row_counts():
    # A fresh app context each time, so we always read the latest data
    with app.app_context():
        return {
            table: db.session.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar()
            for table in TABLES
        }


def build_answers(mode):
    """good = first 3 questions right, the rest wrong. weak = all wrong."""
    with app.app_context():
        questions = db.session.scalars(
            db.select(Question).filter_by(quiz_id=QUIZ_ID).order_by(Question.id)
        ).all()
        answers = []
        expected = 0.0
        for index, question in enumerate(questions):
            options = db.session.scalars(
                db.select(QuestionOption).filter_by(question_id=question.id)
            ).all()
            right = next(o for o in options if o.is_correct)
            wrong = next(o for o in options if not o.is_correct)
            want_right = mode == "good" and index < 3
            chosen = right if want_right else wrong
            answers.append({"questionId": question.id, "selectedOptionId": chosen.id})
            if want_right:
                expected += float(question.marks)
        total = sum(float(q.marks) for q in questions)
        return answers, expected, total


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "good"
    if mode not in ("good", "weak"):
        print("Use: python test_submit.py good   or   python test_submit.py weak")
        return

    before = row_counts()

    status, login = call("/users/login", "POST", {"email": EMAIL, "password": PASSWORD})
    if status != 200:
        print("Login failed:", status, login)
        return
    token = login["token"]

    answers, expected_score, total = build_answers(mode)
    expected_pct = round(expected_score * 100 / total, 2)

    status, result = call(
        "/quiz-submissions", "POST", {"quizId": QUIZ_ID, "answers": answers}, token
    )
    print("Submit status:", status)
    print(json.dumps(result, indent=2))
    print(f"Expected: score {expected_score}, percentage {expected_pct}")
    ok = (status == 200 and result.get("score") == expected_score
          and result.get("percentage") == expected_pct)
    print("Score check:", "MATCH" if ok else "MISMATCH")

    after = row_counts()
    print("\nRow counts (before -> after)")
    for table in TABLES:
        print(f"{table:28} {before[table]} -> {after[table]}")

    _, performance = call("/topic-performance", token=token)
    print("\nTopic performance (test student only):")
    print(json.dumps(performance, indent=2))

    _, recommendations = call("/recommendations", token=token)
    print("\nRecommendations (test student only):")
    print(json.dumps(recommendations, indent=2))


main()
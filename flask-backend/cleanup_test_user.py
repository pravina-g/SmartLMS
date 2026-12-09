from sqlalchemy import text

from app import create_app
from app.extensions import db
from app.models import User

TEST_EMAIL = "teststudent@example.com"
ORIGINAL_COUNTS = {
    "users": 7,
    "quiz_attempts": 13,
    "quiz_answers": 49,
    "student_topic_performance": 3,
    "recommendations": 2,
    "enrollments": 0,
}

app = create_app()


def count(sql, params=None):
    return db.session.execute(text(sql), params or {}).scalar()


def table_counts():
    return {
        table: count(f"SELECT COUNT(*) FROM `{table}`")
        for table in ORIGINAL_COUNTS
    }


with app.app_context():
    user = db.session.scalar(db.select(User).filter_by(email=TEST_EMAIL))

    if user is None:
        print("Test user not found. Nothing to delete.")
    elif user.id <= 7:
        print(f"Stopped: user id {user.id} is one of your original users.")
    else:
        uid = user.id
        print(f"Test user id: {uid}\n")
        print("These rows belong to the test user and will be deleted:")
        print("  quiz_attempts            ",
              count("SELECT COUNT(*) FROM quiz_attempts WHERE student_id = :u",
                    {"u": uid}))
        print("  quiz_answers             ",
              count("SELECT COUNT(*) FROM quiz_answers WHERE attempt_id IN "
                    "(SELECT id FROM quiz_attempts WHERE student_id = :u)",
                    {"u": uid}))
        print("  student_topic_performance",
              count("SELECT COUNT(*) FROM student_topic_performance "
                    "WHERE student_id = :u", {"u": uid}))
        print("  recommendations          ",
              count("SELECT COUNT(*) FROM recommendations WHERE student_id = :u",
                    {"u": uid}))
        print("  enrollments              ",
              count("SELECT COUNT(*) FROM enrollments WHERE student_id = :u",
                    {"u": uid}))
        print("  users                     1\n")

        if input("Type yes to delete them: ").strip().lower() != "yes":
            print("Cancelled. Nothing was deleted.")
        else:
            # Attempts and enrollments first (answers go with their attempts).
            # Deleting the user removes the performance, recommendations
            # and role rows automatically.
            db.session.execute(
                text("DELETE FROM quiz_attempts WHERE student_id = :u"), {"u": uid}
            )
            db.session.execute(
                text("DELETE FROM enrollments WHERE student_id = :u"), {"u": uid}
            )
            db.session.execute(text("DELETE FROM users WHERE id = :u"), {"u": uid})
            db.session.commit()

            now = table_counts()
            print("\nRow counts (original -> now)")
            for table, original in ORIGINAL_COUNTS.items():
                print(f"{table:28} {original} -> {now[table]}")
            print("\nRESULT:",
                  "back to the original counts" if now == ORIGINAL_COUNTS
                  else "counts are different , send me this output")
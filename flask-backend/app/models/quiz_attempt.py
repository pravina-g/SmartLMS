from ..extensions import db
from ..utils.helpers import iso, num


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    student_id = db.Column(db.BigInteger, db.ForeignKey("users.id"),
                           nullable=False)
    quiz_id = db.Column(db.BigInteger,
                        db.ForeignKey("quizzes.id", ondelete="CASCADE"),
                        nullable=False)
    score = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    percentage = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    attempted_at = db.Column(db.DateTime,
                             server_default=db.text("CURRENT_TIMESTAMP"))

    def to_dict(self):
        return {
            "id": self.id,
            "studentId": self.student_id,
            "quizId": self.quiz_id,
            "score": num(self.score),
            "percentage": num(self.percentage),
            "attemptedAt": iso(self.attempted_at),
        }


class QuizAnswer(db.Model):
    __tablename__ = "quiz_answers"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    attempt_id = db.Column(db.BigInteger,
                           db.ForeignKey("quiz_attempts.id", ondelete="CASCADE"),
                           nullable=False)
    question_id = db.Column(db.BigInteger,
                            db.ForeignKey("questions.id", ondelete="CASCADE"),
                            nullable=False)
    selected_option_id = db.Column(
        db.BigInteger,
        db.ForeignKey("question_options.id", ondelete="SET NULL"))
    is_correct = db.Column(db.Boolean, nullable=False, default=False)
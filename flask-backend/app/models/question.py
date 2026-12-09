from ..extensions import db
from ..utils.helpers import num

# Link table: which topics a question tests
question_topics = db.Table(
    "question_topics",
    db.Column("question_id", db.BigInteger,
              db.ForeignKey("questions.id", ondelete="CASCADE"),
              primary_key=True),
    db.Column("topic_id", db.BigInteger,
              db.ForeignKey("topics.id", ondelete="CASCADE"),
              primary_key=True),
)


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.BigInteger,
                        db.ForeignKey("quizzes.id", ondelete="CASCADE"),
                        nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    marks = db.Column(db.Numeric(5, 2), nullable=False, default=1)

    def to_dict(self):
        return {
            "id": self.id,
            "quizId": self.quiz_id,
            "questionText": self.question_text,
            "marks": num(self.marks),
        }


class QuestionOption(db.Model):
    __tablename__ = "question_options"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    question_id = db.Column(db.BigInteger,
                            db.ForeignKey("questions.id", ondelete="CASCADE"),
                            nullable=False)
    option_text = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)

    def to_dict(self):
        # is_correct is deliberately left out, so students can't see answers
        return {
            "id": self.id,
            "questionId": self.question_id,
            "optionText": self.option_text,
        }
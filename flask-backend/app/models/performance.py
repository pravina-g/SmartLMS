from ..extensions import db
from ..utils.helpers import iso, num


class StudentTopicPerformance(db.Model):
    __tablename__ = "student_topic_performance"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    student_id = db.Column(db.BigInteger,
                           db.ForeignKey("users.id", ondelete="CASCADE"),
                           nullable=False)
    topic_id = db.Column(db.BigInteger,
                         db.ForeignKey("topics.id", ondelete="CASCADE"),
                         nullable=False)
    total_questions = db.Column(db.Integer, nullable=False, default=0)
    correct_answers = db.Column(db.Integer, nullable=False, default=0)
    score_percentage = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    performance_status = db.Column(db.String(30), nullable=False,
                                   default="WEAK")
    last_updated = db.Column(db.DateTime,
                             server_default=db.text("CURRENT_TIMESTAMP"))

    __table_args__ = (
        db.UniqueConstraint("student_id", "topic_id", name="uq_student_topic"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "studentId": self.student_id,
            "topicId": self.topic_id,
            "totalQuestions": self.total_questions,
            "correctAnswers": self.correct_answers,
            "scorePercentage": num(self.score_percentage),
            "performanceStatus": self.performance_status,
            "lastUpdated": iso(self.last_updated),
        }
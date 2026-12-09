from ..extensions import db
from ..utils.helpers import iso


class Recommendation(db.Model):
    __tablename__ = "recommendations"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    student_id = db.Column(db.BigInteger,
                           db.ForeignKey("users.id", ondelete="CASCADE"),
                           nullable=False)
    topic_id = db.Column(db.BigInteger,
                         db.ForeignKey("topics.id", ondelete="CASCADE"),
                         nullable=False)
    lesson_id = db.Column(db.BigInteger,
                          db.ForeignKey("lessons.id", ondelete="CASCADE"),
                          nullable=False)
    # These two names match the real column names in your database
    lesson = db.Column(db.Text, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    recommendation_test = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime,
                           server_default=db.text("CURRENT_TIMESTAMP"))
    is_completed = db.Column(db.Boolean, nullable=False, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "studentId": self.student_id,
            "topicId": self.topic_id,
            "lessonId": self.lesson_id,
            "lesson": self.lesson,
            "reason": self.reason,
            "recommendationTest": self.recommendation_test,
            "createdAt": iso(self.created_at),
            "completed": self.is_completed,
        }
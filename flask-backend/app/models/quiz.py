from ..extensions import db
from ..utils.helpers import num


class Quiz(db.Model):
    __tablename__ = "quizzes"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    course_id = db.Column(db.BigInteger,
                          db.ForeignKey("courses.id", ondelete="CASCADE"),
                          nullable=False)
    title = db.Column(db.String(800), nullable=False)
    description = db.Column(db.Text)
    pass_percentage = db.Column(db.Numeric(5, 2), nullable=False, default=50)

    def to_dict(self):
        return {
            "id": self.id,
            "courseId": self.course_id,
            "title": self.title,
            "description": self.description,
            "passPercentage": num(self.pass_percentage),
        }
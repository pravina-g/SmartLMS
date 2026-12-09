from ..extensions import db


class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    lesson_id = db.Column(db.BigInteger,
                          db.ForeignKey("lessons.id", ondelete="CASCADE"),
                          nullable=False)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)

    def to_dict(self):
        return {
            "id": self.id,
            "lessonId": self.lesson_id,
            "name": self.name,
            "description": self.description,
        }
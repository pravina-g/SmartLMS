from ..extensions import db


class Lesson(db.Model):
    __tablename__ = "lessons"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    module_id = db.Column(db.BigInteger,
                          db.ForeignKey("course_modules.id", ondelete="CASCADE"),
                          nullable=False)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text)
    video_url = db.Column(db.String(500))
    lesson_order = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "moduleId": self.module_id,
            "title": self.title,
            "content": self.content,
            "videoUrl": self.video_url,
            "lessonOrder": self.lesson_order,
        }
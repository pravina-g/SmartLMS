from ..extensions import db
from ..utils.helpers import iso, num


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    instructor_id = db.Column(db.BigInteger, db.ForeignKey("users.id"),
                              nullable=False)
    category_id = db.Column(db.BigInteger, db.ForeignKey("categories.id"))
    duration_hours = db.Column(db.Numeric(5, 2))
    created_at = db.Column(db.DateTime,
                           server_default=db.text("CURRENT_TIMESTAMP"))

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "instructorId": self.instructor_id,
            "categoryId": self.category_id,
            "durationHours": num(self.duration_hours),
            "createdAt": iso(self.created_at),
        }


class CourseModule(db.Model):
    __tablename__ = "course_modules"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    course_id = db.Column(db.BigInteger,
                          db.ForeignKey("courses.id", ondelete="CASCADE"),
                          nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    module_order = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "courseId": self.course_id,
            "title": self.title,
            "description": self.description,
            "moduleOrder": self.module_order,
        }
from ..extensions import db
from ..utils.helpers import iso


class Enrollment(db.Model):
    __tablename__ = "enrollments"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    student_id = db.Column(db.BigInteger, db.ForeignKey("users.id"),
                           nullable=False)
    course_id = db.Column(db.BigInteger,
                          db.ForeignKey("courses.id", ondelete="CASCADE"),
                          nullable=False)
    enrolled_at = db.Column(db.DateTime,
                            server_default=db.text("CURRENT_TIMESTAMP"))
    status = db.Column(db.String(30), nullable=False, default="ACTIVE")

    # A student can enroll in a course only once (same rule as the database)
    __table_args__ = (
        db.UniqueConstraint("student_id", "course_id",
                            name="uq_student_course"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "studentId": self.student_id,
            "courseId": self.course_id,
            "enrolledAt": iso(self.enrolled_at),
            "status": self.status,
        }
from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Course, Enrollment
from ..utils.decorators import current_user, roles_required

enrollment_bp = Blueprint(
    "enrollments", __name__, url_prefix="/api/enrollments"
)


def _with_title(enrollment, course):
    data = enrollment.to_dict()
    data["courseTitle"] = course.title
    return data


@enrollment_bp.get("")
@roles_required("STUDENT")
def my_enrollments():
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    # Only the logged-in student's own enrollments
    rows = db.session.execute(
        db.select(Enrollment, Course)
        .join(Course, Course.id == Enrollment.course_id)
        .where(Enrollment.student_id == user.id)
        .order_by(Enrollment.id)
    ).all()

    return jsonify([_with_title(e, c) for e, c in rows])


@enrollment_bp.post("")
@roles_required("STUDENT")
def enroll():
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    data = request.get_json(silent=True)
    course_id = data.get("courseId") if isinstance(data, dict) else None
    if not isinstance(course_id, int) or isinstance(course_id, bool):
        return jsonify(message="courseId is required"), 400

    course = db.session.get(Course, course_id)
    if course is None:
        return jsonify(message="Course not found"), 404

    already = db.session.scalar(
        db.select(Enrollment).filter_by(student_id=user.id, course_id=course_id)
    )
    if already is not None:
        return jsonify(message="You are already enrolled in this course"), 409

    enrollment = Enrollment(
        student_id=user.id, course_id=course_id, status="ACTIVE"
    )
    db.session.add(enrollment)
    try:
        db.session.commit()
    except IntegrityError:
        # Two clicks at the same moment: the database rule stops the second one
        db.session.rollback()
        return jsonify(message="You are already enrolled in this course"), 409

    return jsonify(_with_title(enrollment, course)), 201


@enrollment_bp.delete("/course/<int:course_id>")
@roles_required("STUDENT")
def unenroll(course_id):
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    enrollment = db.session.scalar(
        db.select(Enrollment).filter_by(student_id=user.id, course_id=course_id)
    )
    if enrollment is None:
        return jsonify(message="You are not enrolled in this course"), 404

    db.session.delete(enrollment)
    db.session.commit()
    return jsonify(message="Enrollment removed successfully")
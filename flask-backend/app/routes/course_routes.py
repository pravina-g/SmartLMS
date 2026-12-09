from decimal import Decimal

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Category, Course, User
from ..utils.decorators import current_user, roles_required

course_bp = Blueprint("courses", __name__, url_prefix="/api/courses")


def _is_id(value):
    return isinstance(value, int) and not isinstance(value, bool)


@course_bp.get("")
@jwt_required()
def get_all_courses():
    courses = db.session.scalars(db.select(Course).order_by(Course.id)).all()
    return jsonify([course.to_dict() for course in courses])


@course_bp.get("/<int:course_id>")
@jwt_required()
def get_course(course_id):
    course = db.session.get(Course, course_id)
    if course is None:
        return jsonify(message="Course not found"), 404
    return jsonify(course.to_dict())


@course_bp.post("")
@roles_required("INSTRUCTOR", "ADMIN")
def create_course():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(message="Request body must be JSON"), 400

    title = str(data.get("title") or "").strip()
    if not title or len(title) > 255:
        return jsonify(message="Title is required (255 characters or fewer)"), 400

    description = data.get("description")
    if description is not None and not isinstance(description, str):
        return jsonify(message="Description must be text"), 400

    # If instructorId is not sent, the logged-in user becomes the instructor
    instructor_id = data.get("instructorId")
    if instructor_id is None:
        instructor_id = current_user().id
    if not _is_id(instructor_id) or db.session.get(User, instructor_id) is None:
        return jsonify(message="instructorId must be an existing user"), 400

    category_id = data.get("categoryId")
    if category_id is not None:
        if not _is_id(category_id) or db.session.get(Category, category_id) is None:
            return jsonify(message="categoryId must be an existing category"), 400

    duration = data.get("durationHours")
    if duration is not None:
        valid = (
            isinstance(duration, (int, float))
            and not isinstance(duration, bool)
            and 0 <= duration < 1000
        )
        if not valid:
            return jsonify(message="durationHours must be between 0 and 999.99"), 400
        duration = Decimal(str(duration))

    course = Course(
        title=title,
        description=description,
        instructor_id=instructor_id,
        category_id=category_id,
        duration_hours=duration,
    )
    db.session.add(course)
    db.session.commit()

    return jsonify(course.to_dict()), 201


@course_bp.delete("/<int:course_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_course(course_id):
    course = db.session.get(Course, course_id)
    if course is None:
        return jsonify(message="Course not found"), 404

    db.session.delete(course)
    db.session.commit()
    return jsonify(message="Course deleted successfully")
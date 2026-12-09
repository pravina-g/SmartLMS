from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Course, CourseModule, Lesson, Topic
from ..utils.decorators import roles_required

content_bp = Blueprint("content", __name__, url_prefix="/api")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


def _clean_text(data, key, max_length, required):
    """Returns (value, error)."""
    value = data.get(key)
    if value is None or value == "":
        return (None, f"{key} is required") if required else (None, None)
    if not isinstance(value, str):
        return None, f"{key} must be text"
    value = value.strip()
    if required and not value:
        return None, f"{key} is required"
    if len(value) > max_length:
        return None, f"{key} must be {max_length} characters or fewer"
    return value, None


def _fields(data, specs):
    """specs = [(key, max_length, required), ...]. Returns (values, error)."""
    values = {}
    for key, max_length, required in specs:
        value, error = _clean_text(data, key, max_length, required)
        if error:
            return None, error
        values[key] = value
    return values, None


def _get_one(model, item_id, label):
    item = db.session.get(model, item_id)
    if item is None:
        return jsonify(message=f"{label} not found"), 404
    return jsonify(item.to_dict())


def _delete(model, item_id, label):
    item = db.session.get(model, item_id)
    if item is None:
        return jsonify(message=f"{label} not found"), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify(message=f"{label} deleted successfully")


# ------------------------- Modules -------------------------

@content_bp.get("/modules/course/<int:course_id>")
@jwt_required()
def modules_by_course(course_id):
    modules = db.session.scalars(
        db.select(CourseModule)
        .filter_by(course_id=course_id)
        .order_by(CourseModule.module_order)
    ).all()
    return jsonify([module.to_dict() for module in modules])


@content_bp.get("/modules/<int:module_id>")
@jwt_required()
def get_module(module_id):
    return _get_one(CourseModule, module_id, "Module")


@content_bp.post("/modules")
@roles_required("INSTRUCTOR", "ADMIN")
def create_module():
    data = _body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400

    course_id = data.get("courseId")
    if not _is_int(course_id) or db.session.get(Course, course_id) is None:
        return jsonify(message="courseId must be an existing course"), 400

    values, error = _fields(
        data, [("title", 255, True), ("description", 15000, False)]
    )
    if error:
        return jsonify(message=error), 400

    order = data.get("moduleOrder")
    if not _is_int(order) or order < 0:
        return jsonify(message="moduleOrder must be a whole number (0 or more)"), 400

    module = CourseModule(
        course_id=course_id,
        title=values["title"],
        description=values["description"],
        module_order=order,
    )
    db.session.add(module)
    db.session.commit()
    return jsonify(module.to_dict()), 201


@content_bp.delete("/modules/<int:module_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_module(module_id):
    return _delete(CourseModule, module_id, "Module")


# ------------------------- Lessons -------------------------

@content_bp.get("/lessons/module/<int:module_id>")
@jwt_required()
def lessons_by_module(module_id):
    lessons = db.session.scalars(
        db.select(Lesson)
        .filter_by(module_id=module_id)
        .order_by(Lesson.lesson_order)
    ).all()
    return jsonify([lesson.to_dict() for lesson in lessons])


@content_bp.get("/lessons/<int:lesson_id>")
@jwt_required()
def get_lesson(lesson_id):
    return _get_one(Lesson, lesson_id, "Lesson")


@content_bp.post("/lessons")
@roles_required("INSTRUCTOR", "ADMIN")
def create_lesson():
    data = _body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400

    module_id = data.get("moduleId")
    if not _is_int(module_id) or db.session.get(CourseModule, module_id) is None:
        return jsonify(message="moduleId must be an existing module"), 400

    values, error = _fields(
        data,
        [("title", 255, True), ("content", 15000, False), ("videoUrl", 500, False)],
    )
    if error:
        return jsonify(message=error), 400

    order = data.get("lessonOrder")
    if not _is_int(order) or order < 0:
        return jsonify(message="lessonOrder must be a whole number (0 or more)"), 400

    lesson = Lesson(
        module_id=module_id,
        title=values["title"],
        content=values["content"],
        video_url=values["videoUrl"],
        lesson_order=order,
    )
    db.session.add(lesson)
    db.session.commit()
    return jsonify(lesson.to_dict()), 201


@content_bp.delete("/lessons/<int:lesson_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_lesson(lesson_id):
    return _delete(Lesson, lesson_id, "Lesson")


# ------------------------- Topics -------------------------

@content_bp.get("/topics/lesson/<int:lesson_id>")
@jwt_required()
def topics_by_lesson(lesson_id):
    topics = db.session.scalars(
        db.select(Topic).filter_by(lesson_id=lesson_id).order_by(Topic.id)
    ).all()
    return jsonify([topic.to_dict() for topic in topics])


@content_bp.get("/topics/<int:topic_id>")
@jwt_required()
def get_topic(topic_id):
    return _get_one(Topic, topic_id, "Topic")


@content_bp.post("/topics")
@roles_required("INSTRUCTOR", "ADMIN")
def create_topic():
    data = _body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400

    lesson_id = data.get("lessonId")
    if not _is_int(lesson_id) or db.session.get(Lesson, lesson_id) is None:
        return jsonify(message="lessonId must be an existing lesson"), 400

    values, error = _fields(
        data, [("name", 150, True), ("description", 15000, False)]
    )
    if error:
        return jsonify(message=error), 400

    topic = Topic(
        lesson_id=lesson_id,
        name=values["name"],
        description=values["description"],
    )
    db.session.add(topic)
    db.session.commit()
    return jsonify(topic.to_dict()), 201


@content_bp.delete("/topics/<int:topic_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_topic(topic_id):
    return _delete(Topic, topic_id, "Topic")
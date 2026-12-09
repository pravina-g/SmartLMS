from decimal import Decimal

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Course, Question, QuestionOption, Quiz
from ..utils.decorators import roles_required
from .content_routes import _body, _delete, _fields, _get_one, _is_int

quiz_bp = Blueprint("quizzes", __name__, url_prefix="/api")


def _number(data, key, default, low, high, low_inclusive):
    """Returns (Decimal, error). A missing value uses the default."""
    value = data.get(key, default)
    valid = isinstance(value, (int, float)) and not isinstance(value, bool)
    if valid:
        above_low = value >= low if low_inclusive else value > low
        valid = above_low and value <= high
    if not valid:
        return None, f"{key} must be a number between {low} and {high}"
    return Decimal(str(value)), None


# ------------------------- Quizzes -------------------------

@quiz_bp.get("/quizzes")
@jwt_required()
def all_quizzes():
    quizzes = db.session.scalars(db.select(Quiz).order_by(Quiz.id)).all()
    return jsonify([quiz.to_dict() for quiz in quizzes])


@quiz_bp.get("/quizzes/course/<int:course_id>")
@jwt_required()
def quizzes_by_course(course_id):
    quizzes = db.session.scalars(
        db.select(Quiz).filter_by(course_id=course_id).order_by(Quiz.id)
    ).all()
    return jsonify([quiz.to_dict() for quiz in quizzes])


@quiz_bp.get("/quizzes/<int:quiz_id>")
@jwt_required()
def get_quiz(quiz_id):
    return _get_one(Quiz, quiz_id, "Quiz")


@quiz_bp.post("/quizzes")
@roles_required("INSTRUCTOR", "ADMIN")
def create_quiz():
    data = _body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400

    course_id = data.get("courseId")
    if not _is_int(course_id) or db.session.get(Course, course_id) is None:
        return jsonify(message="courseId must be an existing course"), 400

    values, error = _fields(
        data, [("title", 800, True), ("description", 15000, False)]
    )
    if error:
        return jsonify(message=error), 400

    pass_percentage, error = _number(data, "passPercentage", 50, 0, 100, True)
    if error:
        return jsonify(message=error), 400

    quiz = Quiz(
        course_id=course_id,
        title=values["title"],
        description=values["description"],
        pass_percentage=pass_percentage,
    )
    db.session.add(quiz)
    db.session.commit()
    return jsonify(quiz.to_dict()), 201


@quiz_bp.delete("/quizzes/<int:quiz_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_quiz(quiz_id):
    return _delete(Quiz, quiz_id, "Quiz")


# ------------------------- Questions -------------------------

@quiz_bp.get("/questions/quiz/<int:quiz_id>")
@jwt_required()
def questions_by_quiz(quiz_id):
    questions = db.session.scalars(
        db.select(Question).filter_by(quiz_id=quiz_id).order_by(Question.id)
    ).all()
    return jsonify([question.to_dict() for question in questions])


@quiz_bp.get("/questions/<int:question_id>")
@jwt_required()
def get_question(question_id):
    return _get_one(Question, question_id, "Question")


@quiz_bp.post("/questions")
@roles_required("INSTRUCTOR", "ADMIN")
def create_question():
    data = _body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400

    quiz_id = data.get("quizId")
    if not _is_int(quiz_id) or db.session.get(Quiz, quiz_id) is None:
        return jsonify(message="quizId must be an existing quiz"), 400

    values, error = _fields(data, [("questionText", 15000, True)])
    if error:
        return jsonify(message=error), 400

    marks, error = _number(data, "marks", 1, 0, 999.99, False)
    if error:
        return jsonify(message=error), 400

    question = Question(
        quiz_id=quiz_id, question_text=values["questionText"], marks=marks
    )
    db.session.add(question)
    db.session.commit()
    return jsonify(question.to_dict()), 201


@quiz_bp.delete("/questions/<int:question_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_question(question_id):
    return _delete(Question, question_id, "Question")


# ------------------------- Options -------------------------

@quiz_bp.get("/options/question/<int:question_id>")
@jwt_required()
def options_by_question(question_id):
    options = db.session.scalars(
        db.select(QuestionOption)
        .filter_by(question_id=question_id)
        .order_by(QuestionOption.id)
    ).all()
    # to_dict() never includes the correct answer
    return jsonify([option.to_dict() for option in options])


@quiz_bp.get("/options/<int:option_id>")
@jwt_required()
def get_option(option_id):
    return _get_one(QuestionOption, option_id, "Option")


@quiz_bp.post("/options")
@roles_required("INSTRUCTOR", "ADMIN")
def create_option():
    data = _body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400

    question_id = data.get("questionId")
    if not _is_int(question_id) or db.session.get(Question, question_id) is None:
        return jsonify(message="questionId must be an existing question"), 400

    values, error = _fields(data, [("optionText", 500, True)])
    if error:
        return jsonify(message=error), 400

    # The Java app used the key "correct"; "isCorrect" works too
    correct = data.get("correct", data.get("isCorrect", False))
    if not isinstance(correct, bool):
        return jsonify(message="correct must be true or false"), 400

    option = QuestionOption(
        question_id=question_id,
        option_text=values["optionText"],
        is_correct=correct,
    )
    db.session.add(option)
    db.session.commit()
    return jsonify(option.to_dict()), 201


@quiz_bp.delete("/options/<int:option_id>")
@roles_required("INSTRUCTOR", "ADMIN")
def delete_option(option_id):
    return _delete(QuestionOption, option_id, "Option")
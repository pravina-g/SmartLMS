from flask import Blueprint, current_app, jsonify, request

from ..services.quiz_service import SubmissionError, submit_quiz
from ..services.recommendation_service import generate_recommendations
from ..utils.decorators import current_user, roles_required

submission_bp = Blueprint("submissions", __name__, url_prefix="/api")


def _handle_submission(quiz_id, answers):
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    try:
        result = submit_quiz(user.id, quiz_id, answers)
    except SubmissionError as e:
        return jsonify(message=str(e)), 400

    # The attempt is already saved. Now refresh the recommendations,
    # so they are updated after every quiz submission.
    try:
        generate_recommendations(user.id)
    except Exception:
        current_app.logger.exception("Could not update recommendations")

    return jsonify(result)


def _json_body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


# Same path as the Java app (the dashboard uses this one)
@submission_bp.post("/quiz-submissions")
@roles_required("STUDENT")
def submit_with_quiz_id():
    data = _json_body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400
    return _handle_submission(data.get("quizId"), data.get("answers"))


# Path from your project requirements
@submission_bp.post("/quizzes/<int:quiz_id>/submit")
@roles_required("STUDENT")
def submit_by_url(quiz_id):
    data = _json_body()
    if data is None:
        return jsonify(message="Request body must be JSON"), 400
    return _handle_submission(quiz_id, data.get("answers"))
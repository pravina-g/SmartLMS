from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import StudentTopicPerformance
from ..utils.decorators import current_user

performance_bp = Blueprint("performance", __name__, url_prefix="/api")


@performance_bp.get("/topic-performance")
@jwt_required()
def get_topic_performance():
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    # Only the logged-in student's own records are returned
    records = db.session.scalars(
        db.select(StudentTopicPerformance)
        .filter_by(student_id=user.id)
        .order_by(StudentTopicPerformance.topic_id)
    ).all()

    return jsonify([record.to_dict() for record in records])
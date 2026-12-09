from flask import Blueprint, jsonify

from ..services.recommendation_service import (
    generate_recommendations,
    get_recommendations,
)
from ..utils.decorators import current_user, roles_required

recommendation_bp = Blueprint(
    "recommendations", __name__, url_prefix="/api/recommendations"
)


@recommendation_bp.get("")
@roles_required("STUDENT")
def list_recommendations():
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    return jsonify([item.to_dict() for item in get_recommendations(user.id)])


@recommendation_bp.post("/generate")
@roles_required("STUDENT")
def generate():
    user = current_user()
    if user is None:
        return jsonify(message="Student not found"), 404

    # Returns only the recommendations created in this call, like the Java app
    return jsonify([item.to_dict() for item in generate_recommendations(user.id)])
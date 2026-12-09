from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, jwt_required

from ..services.auth_service import (
    AuthError,
    authenticate,
    create_token,
    register_user,
    revoke_token,
)
from ..utils.decorators import roles_required
from ..utils.validators import validate_login, validate_registration

auth_bp = Blueprint("auth", __name__, url_prefix="/api")


@auth_bp.post("/users/register")
def register():
    data, error = validate_registration(request.get_json(silent=True))
    if error:
        return jsonify(message=error), 400

    try:
        user = register_user(data["name"], data["email"], data["password"])
    except AuthError as e:
        return jsonify(message=e.message), e.status

    # Same fields the Java app returned
    return jsonify(
        id=user.id,
        name=user.name,
        email=user.email,
        role="STUDENT",
        message="User registered successfully",
    ), 201


@auth_bp.post("/users/login")
def login():
    data, error = validate_login(request.get_json(silent=True))
    if error:
        return jsonify(message=error), 400

    try:
        user = authenticate(data["email"], data["password"])
    except AuthError as e:
        return jsonify(message=e.message), e.status

    return jsonify(
        message="Login successful",
        name=user.name,
        email=user.email,
        role=user.primary_role,
        token=create_token(user),
    )


@auth_bp.post("/users/logout")
@jwt_required()
def logout():
    revoke_token(get_jwt()["jti"])
    return jsonify(message="Logged out successfully")


# ---- Small test routes that existed in the Java app ----

@auth_bp.get("/test")
@jwt_required()
def test():
    return "JWT Authentication Successful!"


@auth_bp.get("/roles/student")
@roles_required("STUDENT")
def student_access():
    return "Student access granted!"


@auth_bp.get("/roles/instructor")
@roles_required("INSTRUCTOR")
def instructor_access():
    return "Instructor access granted!"


@auth_bp.get("/roles/admin")
@roles_required("ADMIN")
def admin_access():
    return "Admin access granted!"
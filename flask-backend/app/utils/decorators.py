from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from ..extensions import db
from ..models import User
from ..services.auth_service import is_token_revoked


def roles_required(*allowed_roles):
    """Only logged-in users with one of these roles can use the route.
    Same idea as @PreAuthorize("hasAnyRole(...)") in Java."""

    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            if get_jwt().get("role") not in allowed_roles:
                return jsonify(message="Access denied for your role"), 403
            return function(*args, **kwargs)

        return wrapper

    return decorator


def current_user():
    """The logged-in user (the token subject is the email, like in Java)."""
    return db.session.scalar(db.select(User).filter_by(email=get_jwt_identity()))


def register_jwt_handlers(jwt):
    """Makes every login problem return JSON {"message": "..."} with 401."""

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify(message="Authentication required. Please log in."), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify(message="Invalid token. Please log in again."), 401

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return jsonify(message="Your session has expired. Please log in again."), 401

    @jwt.revoked_token_loader
    def revoked_token(jwt_header, jwt_payload):
        return jsonify(message="You have logged out. Please log in again."), 401

    @jwt.token_in_blocklist_loader
    def token_in_blocklist(jwt_header, jwt_payload):
        return is_token_revoked(jwt_payload["jti"])
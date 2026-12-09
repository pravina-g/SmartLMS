import bcrypt
from flask_jwt_extended import create_access_token
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import Role, User

# After a good login, an old Spring (BCrypt) hash is replaced by a Werkzeug hash.
# Set this to False if you want the old hashes left exactly as they are.
UPGRADE_OLD_HASHES = False

# Ids of logged-out tokens (kept in memory, cleared when the server restarts)
REVOKED_TOKENS = set()


class AuthError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.message = message
        self.status = status


def _is_bcrypt(stored_hash):
    return stored_hash.startswith(("$2a$", "$2b$", "$2y$"))


def verify_password(raw_password, stored_hash):
    try:
        if _is_bcrypt(stored_hash):
            # Hashes created by the old Java app
            return bcrypt.checkpw(
                raw_password.encode("utf-8"), stored_hash.encode("utf-8")
            )
        return check_password_hash(stored_hash, raw_password)
    except ValueError:
        return False


def register_user(name, email, password):
    existing = db.session.scalar(db.select(User).filter_by(email=email))
    if existing is not None:
        raise AuthError("Email already registered", 409)

    student_role = db.session.scalar(db.select(Role).filter_by(name="STUDENT"))
    if student_role is None:
        student_role = Role(name="STUDENT")
        db.session.add(student_role)

    user = User(
        name=name,
        email=email,
        password=generate_password_hash(password),
        enabled=True,
    )
    user.roles.append(student_role)
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise AuthError("Email already registered", 409)

    return user


def authenticate(email, password):
    user = db.session.scalar(db.select(User).filter_by(email=email))

    if user is None or not verify_password(password, user.password):
        raise AuthError("Invalid email or password", 401)

    if not user.enabled:
        raise AuthError("This account is disabled", 403)

    if UPGRADE_OLD_HASHES and _is_bcrypt(user.password):
        user.password = generate_password_hash(password)
        db.session.commit()

    return user


def create_token(user):
    # Same idea as the Java JwtService: subject = email, plus a "role" claim
    return create_access_token(
        identity=user.email,
        additional_claims={"role": user.primary_role},
    )


def revoke_token(jti):
    REVOKED_TOKENS.add(jti)


def is_token_revoked(jti):
    return jti in REVOKED_TOKENS
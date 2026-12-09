import re

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def validate_registration(data):
    """Returns (clean_data, error). error is None when everything is fine."""
    if not isinstance(data, dict):
        return None, "Request body must be JSON"

    name = _text(data.get("name"))
    email = _text(data.get("email"))
    password = data.get("password")

    if not name:
        return None, "Name is required"
    if len(name) > 100:
        return None, "Name must be 100 characters or fewer"
    if not email:
        return None, "Email is required"
    if len(email) > 100 or not EMAIL_PATTERN.match(email):
        return None, "Enter a valid email address"
    if not isinstance(password, str) or len(password) < 8:
        return None, "Password must be at least 8 characters"
    if len(password) > 128:
        return None, "Password must be 128 characters or fewer"

    return {"name": name, "email": email, "password": password}, None


def validate_login(data):
    """Returns (clean_data, error). error is None when everything is fine."""
    if not isinstance(data, dict):
        return None, "Request body must be JSON"

    email = _text(data.get("email"))
    password = data.get("password")

    if not email or not isinstance(password, str) or not password:
        return None, "Email and password are required"

    return {"email": email, "password": password}, None
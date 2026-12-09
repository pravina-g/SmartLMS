def num(value):
    """Decimal -> float, so it is written as a JSON number."""
    return float(value) if value is not None else None


def iso(value):
    """datetime -> ISO text, like Spring's JSON output."""
    return value.isoformat() if value is not None else None
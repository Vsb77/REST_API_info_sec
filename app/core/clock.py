from datetime import datetime, timezone


def utcnow() -> datetime:
    """UTC без tzinfo (как хранится в SQLite); замена устаревшему datetime.utcnow()."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

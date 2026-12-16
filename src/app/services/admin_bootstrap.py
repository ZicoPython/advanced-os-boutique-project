"""Create the configured initial administrator once, without promoting users."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.app.core.security import hash_password
from src.app.models.entities import User


def ensure_admin(db: Session, email: str | None, password: str | None) -> None:
    if not email:
        return
    existing = db.scalar(select(User).where(User.email == email.lower()))
    if existing:
        if existing.role != "admin":
            raise RuntimeError("Configured administrator email belongs to a non-admin account; refusing promotion")
        return
    if not password or len(password) < 20:
        raise RuntimeError("ADMIN_PASSWORD must be configured with at least 20 characters for bootstrap")
    db.add(User(email=email.lower(), password_hash=hash_password(password), role="admin"))
    try:
        db.commit()
    except IntegrityError:
        # Two API workers may bootstrap at once. The unique email index elects one;
        # the other accepts the result only when the winning row is an admin.
        db.rollback()
        existing = db.scalar(select(User).where(User.email == email.lower()))
        if existing is None or existing.role != "admin":
            raise RuntimeError("Administrator bootstrap raced with a non-admin account")

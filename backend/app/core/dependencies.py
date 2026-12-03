from fastapi import Depends, Header
from jose import JWTError
from sqlalchemy.orm import Session
from app.core.exceptions import AppError
from app.core.security import decode_access_token
from app.database.deps import get_db
from app.models.user import User


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise AppError(401, "Authentication required")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        user_id = decode_access_token(token)
    except JWTError as exc:
        raise AppError(401, "Invalid or expired token") from exc
    user = db.get(User, user_id)
    if not user:
        raise AppError(401, "Invalid or expired token")
    return user

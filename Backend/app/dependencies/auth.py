from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import ACCESS_COOKIE, decode_access_token, utcnow
from app.db.session import get_db
from app.models.auth import AuthSession, User


def get_current_user(request: Request, db: Annotated[Session, Depends(get_db)]) -> User:
    token = request.cookies.get(ACCESS_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_access_token(token)
    user = db.scalar(select(User).join(AuthSession, AuthSession.user_id == User.id).where(
        User.id == payload["sub"], User.is_active.is_(True), AuthSession.id == payload["sid"],
        AuthSession.revoked_at.is_(None), AuthSession.expires_at > utcnow()))
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    return user

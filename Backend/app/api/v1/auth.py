from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import case, delete, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (DUMMY_PASSWORD_HASH, REFRESH_COOKIE, clear_auth_cookies,
    create_access_token, csrf_cookie, hash_token, login_bucket, new_token, normalize_username, password_hash,
    require_csrf, set_auth_cookies, utcnow)
from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.auth import AuthSession, LoginAttempt, RefreshToken, User
from app.schemas.auth import Login, Registration, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])
Db = Annotated[Session, Depends(get_db)]
Csrf = Annotated[None, Depends(require_csrf)]


@router.get("/csrf")
def get_csrf(response: Response) -> dict[str, str]:
    return {"csrf_token": csrf_cookie(response)}


# Регистрацию пользователей включим, когда понадобится пользовательская авторизация.
# @router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
# def register(data: Registration, db: Db, _csrf: Csrf) -> User:
#     user = User(username=data.username, password_hash=password_hash.hash(data.password), role="user")
#     db.add(user)
#     try:
#         db.commit()
#     except IntegrityError as exc:
#         db.rollback()
#         raise HTTPException(status_code=409, detail="Registration could not be completed") from exc
#     db.refresh(user)
#     return user


def limit_login(request: Request, db: Session, username: str) -> str:
    now = utcnow()
    cutoff = now - timedelta(minutes=10)
    client_ip = request.client.host if request.client else "unknown"
    client = login_bucket(client_ip, username)
    db.execute(delete(LoginAttempt).where(LoginAttempt.window_started_at < cutoff))
    statement = update(LoginAttempt).where(
        LoginAttempt.client == client,
        or_(LoginAttempt.attempts < 10, LoginAttempt.window_started_at < cutoff),
    ).values(
        attempts=case((LoginAttempt.window_started_at < cutoff, 1), else_=LoginAttempt.attempts + 1),
        window_started_at=case((LoginAttempt.window_started_at < cutoff, now), else_=LoginAttempt.window_started_at),
    )
    if db.execute(statement).rowcount == 1:
        db.commit()
        return client
    try:
        with db.begin_nested():
            db.add(LoginAttempt(client=client, attempts=1, window_started_at=now))
            db.flush()
        db.commit()
        return client
    except IntegrityError:
        if db.execute(statement).rowcount == 1:
            db.commit()
            return client
        db.rollback()
        raise HTTPException(status_code=429, detail="Too many login attempts", headers={"Retry-After": "600"})


@router.post("/login", response_model=UserResponse)
def login(data: Login, request: Request, response: Response, db: Db, _csrf: Csrf) -> User:
    client = limit_login(request, db, data.username)
    user = db.scalar(select(User).where(User.username == normalize_username(data.username)))
    valid = password_hash.verify(data.password, user.password_hash if user else DUMMY_PASSWORD_HASH)
    if not user or not valid or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    db.execute(delete(LoginAttempt).where(LoginAttempt.client == client))
    auth_session = AuthSession(user_id=user.id, expires_at=utcnow() + timedelta(days=get_settings().auth_session_ttl_days))
    db.add(auth_session)
    db.flush()
    token = new_token()
    db.add(RefreshToken(token_hash=hash_token(token), session_id=auth_session.id))
    db.commit()
    set_auth_cookies(response, create_access_token(user.id, auth_session.id), token)
    return user


@router.get("/me", response_model=UserResponse)
def me(response: Response, user: Annotated[User, Depends(get_current_user)]) -> User:
    response.headers["Cache-Control"] = "no-store"
    return user


@router.post("/refresh", response_model=UserResponse)
def refresh(request: Request, response: Response, db: Db, _csrf: Csrf) -> User:
    raw = request.cookies.get(REFRESH_COOKIE, "")
    token = db.get(RefreshToken, hash_token(raw)) if raw else None
    if token is None:
        raise HTTPException(status_code=401, detail="Invalid session")
    now = utcnow()
    auth_session = db.scalar(select(AuthSession).where(AuthSession.id == token.session_id,
        AuthSession.revoked_at.is_(None), AuthSession.expires_at > now))
    if not auth_session:
        raise HTTPException(status_code=401, detail="Invalid session")
    result = db.execute(update(RefreshToken).where(RefreshToken.token_hash == token.token_hash,
        RefreshToken.used_at.is_(None)).values(used_at=now))
    if result.rowcount != 1:
        auth_session.revoked_at = now
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid session")
    user = db.get(User, auth_session.user_id)
    if not user or not user.is_active:
        auth_session.revoked_at = now
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid session")
    replacement = new_token()
    db.add(RefreshToken(token_hash=hash_token(replacement), session_id=auth_session.id))
    db.commit()
    set_auth_cookies(response, create_access_token(user.id, auth_session.id), replacement)
    return user


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: Db, _csrf: Csrf) -> Response:
    raw = request.cookies.get(REFRESH_COOKIE, "")
    token = db.get(RefreshToken, hash_token(raw)) if raw else None
    if token:
        auth_session = db.get(AuthSession, token.session_id)
        if auth_session and auth_session.revoked_at is None:
            auth_session.revoked_at = utcnow()
            db.commit()
    clear_auth_cookies(response)
    response.status_code = 204
    return response

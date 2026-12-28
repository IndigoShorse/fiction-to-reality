import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

import jwt
from fastapi import HTTPException, Request, Response, status
from pwdlib import PasswordHash

from app.core.config import get_settings

password_hash = PasswordHash.recommended()
DUMMY_PASSWORD_HASH = password_hash.hash(secrets.token_urlsafe(32))
ACCESS_COOKIE = "f2r_access"
REFRESH_COOKIE = "f2r_refresh"
CSRF_COOKIE = "f2r_csrf"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def normalize_username(username: str) -> str:
    return username.strip().casefold()


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def login_bucket(client_ip: str, username: str) -> str:
    key = get_settings().jwt_secret_key.get_secret_value().encode()
    return hmac.new(key, f"login-limit:{client_ip}:{normalize_username(username)}".encode(), hashlib.sha256).hexdigest()


def new_token() -> str:
    return secrets.token_urlsafe(32)


def create_access_token(user_id: str, session_id: str) -> str:
    settings = get_settings()
    now = utcnow()
    return jwt.encode({"sub": user_id, "sid": session_id, "type": "access", "iat": now,
                       "exp": now + timedelta(minutes=settings.jwt_access_ttl_minutes)},
                      settings.jwt_secret_key.get_secret_value(), algorithm="HS256")


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, get_settings().jwt_secret_key.get_secret_value(), algorithms=["HS256"],
                             options={"require": ["sub", "sid", "type", "iat", "exp"]})
        if payload["type"] != "access" or not isinstance(payload["sid"], str):
            raise jwt.InvalidTokenError("Invalid token type")
        return payload
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status_code=401, detail="Not authenticated") from exc


def set_auth_cookies(response: Response, access: str, refresh: str) -> None:
    settings = get_settings()
    common = {"httponly": True, "secure": settings.auth_cookie_secure, "samesite": "lax", "path": "/"}
    response.set_cookie(ACCESS_COOKIE, access, max_age=settings.jwt_access_ttl_minutes * 60, **common)
    response.set_cookie(REFRESH_COOKIE, refresh, max_age=settings.auth_session_ttl_days * 86400, **common)
    response.headers["Cache-Control"] = "no-store"


def clear_auth_cookies(response: Response) -> None:
    for key in (ACCESS_COOKIE, REFRESH_COOKIE):
        response.delete_cookie(key, path="/", secure=get_settings().auth_cookie_secure, httponly=True, samesite="lax")
    response.headers["Cache-Control"] = "no-store"


def csrf_cookie(response: Response) -> str:
    token = new_token()
    response.set_cookie(CSRF_COOKIE, token, path="/", secure=get_settings().auth_cookie_secure,
                        httponly=False, samesite="lax")
    response.headers["Cache-Control"] = "no-store"
    return token


def require_csrf(request: Request) -> None:
    origin = request.headers.get("origin", "")
    parsed = urlsplit(origin)
    expected_scheme = "https" if get_settings().auth_cookie_secure else "http"
    if (parsed.scheme != expected_scheme or not parsed.netloc or parsed.netloc.lower() != request.headers.get("host", "").lower()
            or parsed.path or parsed.query or parsed.fragment or parsed.username is not None):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid origin")
    cookie = request.cookies.get(CSRF_COOKIE, "")
    header = request.headers.get("x-csrf-token", "")
    if not cookie or not header or not hmac.compare_digest(cookie.encode(), header.encode()):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid CSRF token")

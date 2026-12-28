import os
import subprocess
import sys
from datetime import timedelta

import jwt
from fastapi import Depends

from app.core.config import get_settings
from app.core.security import hash_token, password_hash, utcnow
from app.db.session import SessionLocal
from app.dependencies.auth import require_admin
from app.main import app
from app.models.auth import AuthSession, RefreshToken, User
from app.schemas.auth import Registration
from pydantic import ValidationError
import pytest


@app.get("/_test/admin")
def admin_route(user: User = Depends(require_admin)):
    return {"username": user.username}


def create_user(username="test_user", role="user"):
    with SessionLocal.begin() as db:
        user = User(username=username, password_hash=password_hash.hash("long-password-123"), role=role)
        db.add(user)


def login(client, csrf, username="test_user", password="long-password-123"):
    return client.post("/auth/login", headers=csrf, json={"username": username, "password": password})


def test_login_role_and_logout(client, csrf):
    create_user()
    assert client.post("/auth/register", headers=csrf, json={"username": "other", "password": "long-password-123"}).status_code == 404
    assert login(client, csrf, password="incorrect").status_code == 401
    response = login(client, csrf, "TEST_USER")
    assert response.status_code == 200
    assert response.json()["role"] == "user"
    assert set(response.json()) == {"id", "username", "role"}
    cookies = response.headers.get_list("set-cookie")
    assert all("HttpOnly" in cookie and "SameSite=lax" in cookie for cookie in cookies)
    assert client.get("/auth/me").json()["username"] == "test_user"
    assert client.get("/_test/admin").status_code == 403
    with SessionLocal.begin() as db:
        user = db.get(User, response.json()["id"])
        user.role = "admin"
    assert client.get("/_test/admin").status_code == 200
    assert client.post("/auth/logout", headers=csrf).status_code == 204
    assert client.get("/auth/me").status_code == 401


def test_refresh_rotation_and_replay_revokes_family(client, csrf):
    create_user()
    assert login(client, csrf).status_code == 200
    original = client.cookies.get("f2r_refresh")
    response = client.post("/auth/refresh", headers=csrf)
    assert response.status_code == 200
    assert client.cookies.get("f2r_refresh") != original
    with SessionLocal() as db:
        assert db.get(RefreshToken, hash_token(original)).used_at is not None
    client.cookies.set("f2r_refresh", original, domain="testserver.local", path="/")
    assert client.post("/auth/refresh", headers=csrf).status_code == 401
    assert client.get("/auth/me").status_code == 401


def test_expired_tampered_and_wrong_type_tokens(client, csrf):
    create_user()
    user = login(client, csrf).json()
    with SessionLocal() as db:
        session = db.query(AuthSession).filter_by(user_id=user["id"]).one()
        session_id = session.id
    secret = get_settings().jwt_secret_key.get_secret_value()
    now = utcnow()
    for token in [
        jwt.encode({"sub": user["id"], "sid": session_id, "type": "access", "iat": now - timedelta(minutes=3), "exp": now - timedelta(minutes=1)}, secret, algorithm="HS256"),
        jwt.encode({"sub": user["id"], "sid": session_id, "type": "refresh", "iat": now, "exp": now + timedelta(minutes=5)}, secret, algorithm="HS256"),
        jwt.encode({"sub": user["id"], "sid": session_id, "type": "access", "iat": now, "exp": now + timedelta(minutes=5)}, "wrong-secret-with-32-characters-123", algorithm="HS256"),
    ]:
        client.cookies.set("f2r_access", token, domain="testserver.local", path="/")
        assert client.get("/auth/me").status_code == 401


def test_csrf_and_origin_are_required(client, csrf):
    create_user()
    data = {"username": "test_user", "password": "long-password-123"}
    assert client.post("/auth/login", json=data).status_code == 403
    assert client.post("/auth/login", json=data, headers={**csrf, "origin": "http://evil.example"}).status_code == 403
    assert client.post("/auth/login", json=data, headers={**csrf, "x-csrf-token": "wrong"}).status_code == 403
    assert client.post("/auth/login", json=data, headers=csrf).status_code == 200


def test_disabled_user_and_expired_session_cannot_authenticate(client, csrf):
    create_user()
    user = login(client, csrf).json()
    with SessionLocal.begin() as db:
        db.get(User, user["id"]).is_active = False
    assert client.get("/auth/me").status_code == 401
    assert client.post("/auth/refresh", headers=csrf).status_code == 401

    with SessionLocal.begin() as db:
        db.get(User, user["id"]).is_active = True
    assert login(client, csrf).status_code == 200
    with SessionLocal.begin() as db:
        sessions = db.query(AuthSession).filter_by(user_id=user["id"]).all()
        for session in sessions:
            session.expires_at = utcnow() - timedelta(seconds=1)
    assert client.get("/auth/me").status_code == 401
    assert client.post("/auth/refresh", headers=csrf).status_code == 401


def test_username_validation_and_normalization():
    assert Registration(username="  ПрИмер_01  ", password="long-password-123").username == "пример_01"
    with pytest.raises(ValidationError):
        Registration(username="bad name", password="long-password-123")
    with pytest.raises(ValidationError):
        Registration(username="ab", password="long-password-123")


def test_login_throttle(client, csrf):
    for _ in range(10):
        assert login(client, csrf, password="wrong").status_code == 401
    assert login(client, csrf, password="wrong").status_code == 429


def test_admin_command_does_not_escalate_existing_user(client, csrf):
    create_user()
    env = {**os.environ, "ADMIN_USERNAME": "TEST_USER", "ADMIN_PASSWORD": "a-strong-password"}
    result = subprocess.run([sys.executable, "-m", "app.commands.create_admin"], env=env, capture_output=True, text=True)
    assert result.returncode == 1
    assert env["ADMIN_PASSWORD"] not in result.stdout + result.stderr
    with SessionLocal() as db:
        assert db.query(User).filter_by(username="test_user").one().role == "user"
    env["ADMIN_USERNAME"] = "Admin_User"
    result = subprocess.run([sys.executable, "-m", "app.commands.create_admin"], env=env, capture_output=True, text=True)
    assert result.returncode == 0
    with SessionLocal() as db:
        admin = db.query(User).filter_by(username="admin_user").one()
        assert admin.role == "admin"
        assert password_hash.verify(env["ADMIN_PASSWORD"], admin.password_hash)
    response = login(client, csrf, "admin_user", env["ADMIN_PASSWORD"])
    assert response.status_code == 200
    assert client.get("/_test/admin").status_code == 200

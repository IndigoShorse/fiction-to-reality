import os
import tempfile
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

TEST_DIR = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(TEST_DIR.name) / "test.db").as_posix()
os.environ["JWT_SECRET_KEY"] = "test-only-secret-key-with-at-least-32-characters"
os.environ["AUTH_COOKIE_SECURE"] = "false"

from app.db.session import engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def database():
    config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    command.upgrade(config, "head")
    yield
    with engine.begin() as connection:
        for table in ("refresh_tokens", "auth_sessions", "users", "login_attempts"):
            connection.execute(text(f"DELETE FROM {table}"))


@pytest.fixture
def client():
    with TestClient(app, base_url="http://testserver") as test_client:
        yield test_client


def pytest_sessionfinish(session, exitstatus):
    engine.dispose()


@pytest.fixture
def csrf(client):
    response = client.get("/auth/csrf")
    assert response.status_code == 200
    return {"origin": "http://testserver", "x-csrf-token": response.json()["csrf_token"]}

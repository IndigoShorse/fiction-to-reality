from fastapi import FastAPI
from sqlalchemy import text

from app.core.config import get_settings
from app.db.session import engine
from app.api.v1.auth import router as auth_router


settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(auth_router)


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "environment": settings.app_env}

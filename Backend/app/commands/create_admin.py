import os
import sys

from dotenv import load_dotenv
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.security import password_hash
from app.db.session import SessionLocal
from app.models.auth import User
from app.schemas.auth import Registration


def main() -> int:
    load_dotenv(dotenv_path=".env", override=False)
    try:
        data = Registration(username=os.environ.get("ADMIN_USERNAME", ""),
                            password=os.environ.get("ADMIN_PASSWORD", ""))
    except ValidationError:
        print("Set valid ADMIN_USERNAME and ADMIN_PASSWORD (at least 8 characters).", file=sys.stderr)
        return 1
    if data.password == "replace-with-a-strong-password":
        print("Replace the example administrator password before running this command.", file=sys.stderr)
        return 1
    with SessionLocal() as db:
        if db.scalar(select(User.id).where(User.username == data.username)):
            print("A user with that username already exists; no changes were made.", file=sys.stderr)
            return 1
        db.add(User(username=data.username, password_hash=password_hash.hash(data.password), role="admin"))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            print("A user with that username already exists; no changes were made.", file=sys.stderr)
            return 1
    print("Administrator created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

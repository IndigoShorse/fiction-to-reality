from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext

from app.db.session import Base, engine


def test_migration_matches_models():
    with engine.connect() as connection:
        differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)
    assert differences == []

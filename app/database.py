from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings


class Base(DeclarativeBase):
    pass


engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})


@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def migrate_legacy_schema():
    """Add account ownership columns to databases created before authentication existed."""
    ownership_tables = ("user_profile", "meals", "meal_plans", "weight_logs")
    with engine.begin() as connection:
        inspector = inspect(connection)
        tables = set(inspector.get_table_names())
        if "weight_logs" in tables and any(
            constraint.get("column_names") == ["log_date"]
            for constraint in inspector.get_unique_constraints("weight_logs")
        ):
            connection.execute(text("ALTER TABLE weight_logs RENAME TO weight_logs_pre_auth"))
            connection.execute(text("""
                CREATE TABLE weight_logs (
                    id INTEGER NOT NULL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    log_date DATE NOT NULL,
                    weight_kg FLOAT NOT NULL
                )
            """))
            connection.execute(text("""
                INSERT INTO weight_logs (id, user_id, log_date, weight_kg)
                SELECT id, NULL, log_date, weight_kg FROM weight_logs_pre_auth
            """))
            connection.execute(text("DROP TABLE weight_logs_pre_auth"))
            inspector = inspect(connection)
        for table in ownership_tables:
            if table not in tables:
                continue
            columns = {column["name"] for column in inspector.get_columns(table)}
            if "user_id" not in columns:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)"))
            connection.execute(text(f"CREATE INDEX IF NOT EXISTS ix_{table}_user_id ON {table} (user_id)"))

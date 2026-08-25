from pathlib import Path
import logging
import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

logger = logging.getLogger("dbaas.db")

_BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(_BACKEND_DIR / ".env")

_MAINTENANCE_DB = "postgres"


def _env(key: str, default: str | None = None) -> str | None:
    value = os.getenv(key, default)
    if value is None:
        return None
    return value.strip().strip('"').strip("'")


def _require_env(key: str) -> str:
    value = _env(key)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {key}")
    return value


def _is_safe_identifier(name: str) -> bool:
    return bool(name) and name.replace("_", "").isalnum()


def _connect(dbname: str, user: str, password: str):
    return psycopg2.connect(
        dbname=dbname,
        user=user,
        password=password,
        host=_require_env("DB_HOST"),
        port=_env("DB_PORT", "5432"),
    )


def _admin_connect(dbname: str):
    return _connect(
        dbname=dbname,
        user=_require_env("DB_ADMIN_USER"),
        password=_require_env("DB_ADMIN_PASSWORD"),
    )


def bootstrap_postgres() -> None:
    """Create DB_USERNAME, DB_NAME, and grants using the Postgres admin role."""
    app_user = _require_env("DB_USERNAME")
    app_password = _require_env("DB_PASSWORD")
    db_name = _require_env("DB_NAME")

    if not _is_safe_identifier(app_user) or not _is_safe_identifier(db_name):
        raise ValueError("DB_USERNAME and DB_NAME must be alphanumeric/underscore")

    conn = _admin_connect(_MAINTENANCE_DB)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (app_user,))
            if cursor.fetchone():
                cursor.execute(
                    sql.SQL("ALTER USER {} WITH PASSWORD {} CREATEDB").format(
                        sql.Identifier(app_user),
                        sql.Literal(app_password),
                    )
                )
                logger.info("Postgres role '%s' already existed; password updated", app_user)
            else:
                cursor.execute(
                    sql.SQL("CREATE USER {} WITH PASSWORD {} CREATEDB").format(
                        sql.Identifier(app_user),
                        sql.Literal(app_password),
                    )
                )
                logger.info("Created Postgres role '%s'", app_user)

            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            if cursor.fetchone():
                cursor.execute(
                    sql.SQL("ALTER DATABASE {} OWNER TO {}").format(
                        sql.Identifier(db_name),
                        sql.Identifier(app_user),
                    )
                )
                logger.info("Database '%s' already existed; owner set to '%s'", db_name, app_user)
            else:
                cursor.execute(
                    sql.SQL("CREATE DATABASE {} OWNER {}").format(
                        sql.Identifier(db_name),
                        sql.Identifier(app_user),
                    )
                )
                logger.info("Created database '%s' owned by '%s'", db_name, app_user)

            cursor.execute(
                sql.SQL("GRANT ALL PRIVILEGES ON DATABASE {} TO {}").format(
                    sql.Identifier(db_name),
                    sql.Identifier(app_user),
                )
            )
    finally:
        conn.close()

    db_conn = _admin_connect(db_name)
    db_conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        with db_conn.cursor() as cursor:
            cursor.execute(
                sql.SQL("GRANT ALL ON SCHEMA public TO {}").format(sql.Identifier(app_user))
            )
            cursor.execute(
                sql.SQL("ALTER SCHEMA public OWNER TO {}").format(sql.Identifier(app_user))
            )
    finally:
        db_conn.close()

    logger.info("Postgres bootstrap complete for database '%s'", db_name)


def _build_db_url(db_name: str) -> str:
    user = quote_plus(_require_env("DB_USERNAME"))
    password = quote_plus(_require_env("DB_PASSWORD"))
    host = _require_env("DB_HOST")
    port = _env("DB_PORT", "5432")
    return f"postgresql://{user}:{password}@{host}:{port}/{db_name}"


DB_NAME = _require_env("DB_NAME")
DB_URL = _build_db_url(DB_NAME)
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


def init_db() -> None:
    import db.models  # noqa: F401  registers models on Base.metadata

    bootstrap_postgres()
    Base.metadata.create_all(bind=engine)
    logger.info("Tables are ready in database '%s'", DB_NAME)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

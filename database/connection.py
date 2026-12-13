from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.config import get_settings, ROOT


settings = get_settings()
url = settings.database_url.strip()

# Support PostgreSQL URLs from cloud hosting providers.
if url.startswith("postgres://"):
    url = url.replace("postgres://", "postgresql+psycopg://", 1)
elif url.startswith("postgresql://"):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)

# Resolve relative SQLite paths from the project root.
if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
    db_file = (ROOT / url.replace("sqlite:///", "", 1)).resolve()
    db_file.parent.mkdir(parents=True, exist_ok=True)
    url = f"sqlite:///{db_file.as_posix()}"

engine = create_engine(
    url,
    connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    import database.models
    Base.metadata.create_all(bind=engine)

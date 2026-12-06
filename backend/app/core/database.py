from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings


def _normalise_db_url(url: str) -> str:
    """Ensure the URL uses the psycopg2 dialect.

    Plain `postgresql://` defaults to the `psycopg` (v3) driver in SQLAlchemy 2.x,
    but this project installs `psycopg2-binary`. Rewrite the scheme so the URL in
    .env can stay user-friendly.
    """
    if url.startswith("postgres://"):  # some hosts hand out the legacy scheme
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


# Engine configuration
engine = create_engine(
    _normalise_db_url(settings.DATABASE_URL),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    pool_recycle=300,  # free hosted DBs drop idle connections
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency that provides a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

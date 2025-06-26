from sqlalchemy.engine import Engine
from sqlmodel import create_engine


def create_engine_instance(db_url: str | None = None) -> Engine:
    db_url = db_url or "sqlite:///./books.db"
    return create_engine(db_url, echo=False)

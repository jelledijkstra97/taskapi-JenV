from pathlib import Path
from sqlalchemy import create_engine, Engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import StaticPool

class Base(DeclarativeBase):
    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

def create_db_engine(database_path: Path | str) -> Engine:
    if str(database_path) == ":memory:":
        # Temporary in-memory database, useful for testing
        return create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

    path = Path(database_path).resolve()
    # Make sure the database path exists
    path.parent.mkdir(parents=True, exist_ok=True)  # create data/ if missing

    # URL.create avoids mistakes with the slash count in sqlite:/// URLs
    return create_engine(URL.create("sqlite", database=str(path)))

def create_session_factory(engine: Engine) -> sessionmaker:
    # expire_on_commit=False so objects stay readable after the session closes
    return sessionmaker(bind=engine, expire_on_commit=False)
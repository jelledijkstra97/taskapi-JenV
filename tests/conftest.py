import pytest
from src.app import create_app
from src.db import create_db_engine, create_session_factory
from src.repositories.tasks import TaskRepository

IN_MEMORY_SQLITE_PATH = ":memory:"

@pytest.fixture
def db_engine():
    engine = create_db_engine(IN_MEMORY_SQLITE_PATH)
    yield engine

@pytest.fixture
def session_maker(db_engine):
    session_factory = create_session_factory(db_engine)
    yield session_factory

@pytest.fixture
def app(monkeypatch, db_engine):
    """Initialize a test app with all required environment variables."""

    env = {
        "APP_ENV": "testing",
        "DATABASE_LOCATION": IN_MEMORY_SQLITE_PATH,
    }

    for key, value in env.items():
        monkeypatch.setenv(key, value)

    app = create_app(db_engine)
    app.config.update(TESTING=True)

    yield app

@pytest.fixture
def task_repository(session_maker):
    task_repository = TaskRepository(session_maker)
    yield task_repository

@pytest.fixture
def client(app):
  return app.test_client()

@pytest.fixture
def create_task(task_repository):
    """Helper that creates a task through the TaskRepository and returns its data."""

    def _create(name="Test task", deadline=None):
        task = task_repository.create({'name': name, 'deadline':deadline})
        return task.to_dict()

    return _create
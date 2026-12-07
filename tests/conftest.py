import pytest, tempfile, shutil
from src.app import create_app
from src.db import create_db_engine, create_session_factory
from src.repositories.tasks import TaskRepository
from src.models.task import Task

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
def app(request, monkeypatch, db_engine, local_file_storage_location):
    """Initialize a test app with all required environment variables."""

    env = {
        "APP_ENV": "testing",
        "DATABASE_LOCATION": IN_MEMORY_SQLITE_PATH,
        "LOCAL_FILE_STORAGE_PATH": local_file_storage_location,
    }

    marker = request.node.get_closest_marker("env")
    if marker:
        env.update(marker.kwargs)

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

    def _create(name="Test task", deadline=None) -> Task:
        return task_repository.create({'name': name, 'deadline':deadline})

    return _create

@pytest.fixture
def local_file_storage_location():
    """Temporary directory cleaned after testing"""

    dir = tempfile.mkdtemp()

    yield dir

    shutil.rmtree(dir)
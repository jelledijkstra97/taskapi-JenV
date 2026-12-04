import pytest
from src.app import create_app

@pytest.fixture
def app(monkeypatch):
    """Initialize a test app with all required environment variables."""

    env = {
        "APP_ENV": "testing",
        "DATABASE_LOCATION": ":memory:",
    }

    for key, value in env.items():
        monkeypatch.setenv(key, value)

    app = create_app()
    app.config.update(TESTING=True)

    yield app

@pytest.fixture
def client(app):
  return app.test_client()

@pytest.fixture
def create_task(client):
    """Helper that creates a task through the API and returns its data."""

    def _create(name="Test task", deadline=None):
        resp = client.post("/api/v1/tasks", json={"name": name, "deadline": deadline})
        assert resp.status_code == 200
        return resp.get_json()["data"]

    return _create
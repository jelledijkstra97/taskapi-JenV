import pytest

@pytest.mark.env(BASIC_AUTH_ENABLED="true", BASIC_AUTH_USERNAME="admin", BASIC_AUTH_PASSWORD="secret")
def test_requires_auth(client):
    assert client.get("/api/v1/tasks").status_code == 401
    assert client.get("/api/v1/tasks", auth=("admin", "secret")).status_code == 200
    assert client.get("/api/v1/health").status_code == 200  # exempt route

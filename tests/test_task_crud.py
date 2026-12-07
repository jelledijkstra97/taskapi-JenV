def test_get_tasks(client, create_task):
    create_task("Task 1")
    create_task("Task 2")

    resp = client.get("/api/v1/tasks/all")
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]) == 2

def test_get_tasks_filtered(client, create_task):
    create_task("Task 1")
    create_task("Task xyz")
    create_task("Task def")

    resp = client.get("/api/v1/tasks?search_string=xyz")
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]["items"]) == 1

def test_get_tasks_sorted(client, create_task):
    create_task("Task def")
    create_task("Task xyz")
    create_task("Task abc")

    resp = client.get("/api/v1/tasks?sort_by=name")
    assert resp.status_code == 200
    items = resp.get_json()["data"]["items"]
    assert len(items) == 3
    assert items[0]["name"] == "Task abc"

    resp = client.get("/api/v1/tasks?sort_by=name:desc")
    assert resp.status_code == 200
    items = resp.get_json()["data"]["items"]
    assert len(items) == 3
    assert items[0]["name"] == "Task xyz"

def get_tasks_paginated(client, create_task):
    for i in range(12):
        create_task(f"Task {i}")

    resp = client.get("/api/v1/tasks")
    assert resp.status_code == 200
    assert resp.get_json()["data"]["total_records"] == 12
    assert len(resp.get_json()["data"]["items"]) == 10

    resp = client.get("/api/v1/tasks?page=2")
    assert resp.status_code == 200
    assert resp.get_json()["data"]["total_records"] == 12
    assert len(resp.get_json()["data"]["items"]) == 2

def test_create_task(client):
    data = {"name": "CREATED TASK"}

    resp = client.post("/api/v1/tasks", json=data)
    assert resp.status_code == 200
    assert resp.get_json()["data"]["name"] == data["name"]

def test_create_task_fails_on_invalid_data(client):
    data = {"random_key": "test"}

    resp = client.post("/api/v1/tasks", json=data)
    assert resp.status_code == 400

def test_get_task(client, create_task):
    name = "CREATED TASK"
    id = create_task(name).id

    resp = client.get(f'/api/v1/tasks/{id}')
    assert resp.status_code == 200
    assert resp.get_json()["data"]["name"] == name

def test_get_task_fails_on_unknown_id(client, create_task):
    id = create_task("Task 1").id

    resp = client.get(f'/api/v1/tasks/{id+1}')
    assert resp.status_code == 404

def test_update_task(client, create_task):
    id = create_task("Task 1").id

    name = "UPDATED TASK"
    data = {"name": name}

    resp = client.put(f'/api/v1/tasks/{id}', json=data)
    assert resp.status_code == 200

    resp = client.get(f'/api/v1/tasks/{id}')
    assert resp.status_code == 200
    assert resp.get_json()["data"]["name"] == name

def test_update_task_fails_on_invalid_data(client, create_task):
    id = create_task("Task 1").id

    data = {"name": None}

    resp = client.put(f'/api/v1/tasks/{id}', json=data)
    assert resp.status_code == 400

def test_update_task_fails_on_unknown_id(client, create_task):
    id = create_task("Task 1").id

    resp = client.put(f'/api/v1/tasks/{id+1}', json={})
    assert resp.status_code == 404

def test_delete_task(client, create_task):
    id = create_task("Task 1").id
    create_task("Task 2")

    resp = client.delete(f'/api/v1/tasks/{id}')
    assert resp.status_code == 204

    resp = client.get('/api/v1/tasks/all')
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]) == 1

def test_delete_task_fails_on_unknown_id(client):
    resp = client.delete('/api/v1/tasks/123')
    assert resp.status_code == 404
import pytest
from app.main import app, TASKS


@pytest.fixture
def client():
    TASKS.clear()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_create_task(client):
    r = client.post("/api/tasks", json={"title": "Сдать СРО 14"})
    assert r.status_code == 201
    assert r.get_json()["id"] == 1


def test_create_task_without_title(client):
    r = client.post("/api/tasks", json={})
    assert r.status_code == 400


def test_list_tasks(client):
    client.post("/api/tasks", json={"title": "A"})
    client.post("/api/tasks", json={"title": "B"})
    assert len(client.get("/api/tasks").get_json()) == 2


def test_complete_task(client):
    client.post("/api/tasks", json={"title": "A"})
    r = client.patch("/api/tasks/1")
    assert r.get_json()["done"] is True


def test_complete_missing_task(client):
    assert client.patch("/api/tasks/99").status_code == 404

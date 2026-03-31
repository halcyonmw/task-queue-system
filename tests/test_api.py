import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["name"] == "Task Queue System"

def test_health():
    response = client.get("/health")
    assert response.status_code == 200

def test_create_task():
    task_data = {
        "task_type": "resize_image",
        "params": {
            "url": "https://picsum.photos/200/300",
            "width": 100,
            "height": 100
        }
    }
    response = client.post("/api/v1/tasks/", json=task_data)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "pending"
    assert data["task_type"] == "resize_image"
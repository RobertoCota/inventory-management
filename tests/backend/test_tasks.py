"""
Tests for the tasks API endpoints.
"""
import pytest

import main


@pytest.fixture(autouse=True)
def reset_tasks():
    """Tasks live in module-level memory, so clear them to keep tests independent."""
    main.tasks.clear()
    yield
    main.tasks.clear()


NEW_TASK = {"title": "Review stock", "priority": "high", "dueDate": "2025-10-08"}


class TestTasksEndpoints:
    """Test suite for task endpoints."""

    def test_get_tasks_empty(self, client):
        """Test that no tasks exist initially (mock tasks live in the frontend)."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_task(self, client):
        """Test creating a task."""
        response = client.post("/api/tasks", json=NEW_TASK)
        assert response.status_code == 201

        task = response.json()
        assert task["title"] == NEW_TASK["title"]
        assert task["priority"] == "high"
        assert task["dueDate"] == "2025-10-08"
        assert task["status"] == "pending"
        # IDs start at 1000 so they never collide with the frontend mock task IDs
        assert task["id"] >= 1000

    def test_create_task_missing_title(self, client):
        """Test validation when required fields are missing."""
        response = client.post("/api/tasks", json={"priority": "low", "dueDate": "2025-10-08"})
        assert response.status_code == 422

    def test_created_task_is_listed_first(self, client):
        """Test that the newest task is returned first."""
        client.post("/api/tasks", json=NEW_TASK)
        second = client.post("/api/tasks", json={**NEW_TASK, "title": "Second"}).json()

        tasks = client.get("/api/tasks").json()
        assert len(tasks) == 2
        assert tasks[0]["id"] == second["id"]

    def test_toggle_task(self, client):
        """Test toggling a task between pending and completed."""
        task_id = client.post("/api/tasks", json=NEW_TASK).json()["id"]

        response = client.patch(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        response = client.patch(f"/api/tasks/{task_id}")
        assert response.json()["status"] == "pending"

    def test_toggle_nonexistent_task(self, client):
        """Test toggling a task that doesn't exist."""
        response = client.patch("/api/tasks/999999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_delete_task(self, client):
        """Test deleting a task."""
        task_id = client.post("/api/tasks", json=NEW_TASK).json()["id"]

        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert client.get("/api/tasks").json() == []

    def test_delete_nonexistent_task(self, client):
        """Test deleting a task that doesn't exist."""
        response = client.delete("/api/tasks/999999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

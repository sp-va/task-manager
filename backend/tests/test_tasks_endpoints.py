import pytest
from httpx import AsyncClient

from models.tasks import TaskModel
from tests.fixtures import setup_db, db_session, client, test_task  # noqa


@pytest.mark.asyncio
async def test_add_task(client: AsyncClient):
    data = {"name": "Новая задача", "description": "Описание новой задачи"}
    response = await client.post("/tasks", json=data)
    assert response.status_code == 200
    assert "result" in response.json()


@pytest.mark.asyncio
async def test_get_task_by_id(client: AsyncClient, test_task: TaskModel):
    response = await client.get(f"/tasks/{test_task.id}")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["name"] == test_task.name
    assert json_data["description"] == test_task.description


@pytest.mark.asyncio
async def test_list_tasks(client: AsyncClient, test_task: TaskModel):
    response = await client.get("/tasks")
    assert response.status_code == 200
    tasks = response.json()
    assert any(t["id"] == str(test_task.id) for t in tasks)


@pytest.mark.asyncio
async def test_search_tasks(client: AsyncClient,):
    response = await client.get("/tasks/search", params={"name": "ва"})
    assert response.status_code == 200
    tasks = response.json()
    assert any("ва" in t["name"] for t in tasks)


@pytest.mark.asyncio
async def test_update_task_status(client: AsyncClient, test_task: TaskModel):
    response = await client.patch(f"/tasks/{test_task.id}?new_status=completed")
    assert response.status_code == 200
    assert response.json() == {"result": "success"}


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient, test_task: TaskModel):
    response = await client.delete(f"/tasks/{test_task.id}")
    assert response.status_code == 204

    get_response = await client.get(f"/tasks/{test_task.id}")
    assert get_response.status_code == 404

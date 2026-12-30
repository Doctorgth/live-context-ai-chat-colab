import pytest


@pytest.mark.asyncio
async def test_list_and_auto_create_workspace(client):
    response = await client.get("/api/workspaces")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["name"] == "Основной диалог"


@pytest.mark.asyncio
async def test_create_update_clone_delete_workspace(client):
    res_create = await client.post("/api/workspaces", json={"name": "Тестовый диалог"})
    assert res_create.status_code == 201
    ws_id = res_create.json()["id"]

    res_update = await client.put(
        f"/api/workspaces/{ws_id}",
        json={
            "name": "Обновлённый",
            "temperature": 0.4,
            "context_depth": 20,
            "memory_enabled": True,
            "optimize_enabled": True,
        },
    )
    assert res_update.status_code == 200
    updated = res_update.json()
    assert updated["name"] == "Обновлённый"
    assert updated["memory_enabled"] is True
    assert updated["optimize_enabled"] is True

    res_clone = await client.post(
        "/api/workspaces",
        json={"name": "Копия", "base_workspace_id": ws_id},
    )
    assert res_clone.status_code == 201
    assert res_clone.json()["id"] != ws_id

    res_del = await client.delete(f"/api/workspaces/{ws_id}")
    assert res_del.status_code == 204
    res_get = await client.get(f"/api/workspaces/{ws_id}")
    assert res_get.status_code == 404
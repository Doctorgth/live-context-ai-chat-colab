import pytest
from app.repositories.workspace_repo import WorkspaceRepository


@pytest.mark.asyncio
async def test_message_crud_and_pagination(client):
    res_ws = await client.post("/api/workspaces", json={"name": "Диалог Сообщений"})
    ws_id = res_ws.json()["id"]

    repo = WorkspaceRepository()
    m1 = await repo.add_message(ws_id, {"role": "user", "content": "Сообщение 1"})
    m2 = await repo.add_message(ws_id, {"role": "assistant", "content": "Ответ 1"})
    await repo.add_message(ws_id, {"role": "user", "content": "Сообщение 2", "is_important": True})

    res_msgs = await client.get(f"/api/workspaces/{ws_id}/messages")
    assert res_msgs.status_code == 200
    assert len(res_msgs.json()) == 3

    res_update = await client.put(
        f"/api/workspaces/{ws_id}/messages/{m1['id']}",
        json={"content": "Обновлено 1", "is_important": True},
    )
    assert res_update.status_code == 200
    assert res_update.json()["is_important"] is True

    res_del = await client.delete(f"/api/workspaces/{ws_id}/messages/{m2['id']}")
    assert res_del.status_code == 204

    res_after = await client.get(f"/api/workspaces/{ws_id}/messages")
    assert len(res_after.json()) == 2
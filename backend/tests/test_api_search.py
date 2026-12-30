import pytest
from app.repositories.workspace_repo import WorkspaceRepository


@pytest.mark.asyncio
async def test_search_messages_endpoint(client):
    res_ws = await client.post("/api/workspaces", json={"name": "Поисковый Диалог"})
    ws_id = res_ws.json()["id"]

    repo = WorkspaceRepository()
    await repo.add_message(ws_id, {"role": "user", "content": "Как настроить FastAPI и Colab?"})
    await repo.add_message(ws_id, {"role": "assistant", "content": "FastAPI запускается без туннелей."})

    res_search = await client.get("/api/search", params={"q": "FastAPI"})
    assert res_search.status_code == 200
    assert len(res_search.json()["results"]) == 2

    res_case = await client.get("/api/search", params={"q": "fastapi", "case_sensitive": True})
    assert len(res_case.json()["results"]) == 0
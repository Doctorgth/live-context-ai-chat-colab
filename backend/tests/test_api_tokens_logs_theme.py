import pytest
from app.repositories.log_repo import LogRepository


@pytest.mark.asyncio
async def test_count_tokens_endpoint(client):
    res_ws = await client.post("/api/workspaces", json={"name": "Проект Токенов"})
    ws_id = res_ws.json()["id"]

    res = await client.post(
        "/api/tokens/count",
        json={"workspace_id": ws_id, "message": "Привет! Сколько токенов?", "images": []},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["total_tokens"] > 0
    assert "parts" in data


@pytest.mark.asyncio
async def test_logs_endpoint(client):
    log_repo = LogRepository()
    await log_repo.add_log("Тестовая запись 1")
    await log_repo.add_log("Тестовая запись 2")

    res_get = await client.get("/api/logs")
    assert res_get.status_code == 200
    assert len(res_get.json()["logs"]) >= 2

    res_clear = await client.delete("/api/logs")
    assert res_clear.status_code == 204
    res_after = await client.get("/api/logs")
    assert len(res_after.json()["logs"]) == 0


@pytest.mark.asyncio
async def test_theme_endpoint(client):
    res_get = await client.get("/api/theme")
    assert res_get.status_code == 200
    theme_data = res_get.json()
    # По умолчанию — белая тема, кастомная палитра — фиолетовая
    assert theme_data["active_theme"] == "light"
    assert theme_data["colors"]["accent"] == "168 85 247"

    theme_data["active_theme"] = "custom"
    theme_data["color_scheme"] = "dark"
    res_post = await client.post("/api/theme", json=theme_data)
    assert res_post.status_code == 200
    assert res_post.json()["status"] == "ok"

    res_check = await client.get("/api/theme")
    assert res_check.json()["active_theme"] == "custom"
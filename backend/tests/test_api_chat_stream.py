import pytest


@pytest.mark.asyncio
async def test_chat_stream_mock_with_memory_execution(client):
    # Включаем Mock режим для теста стриминга
    await client.put("/api/models/config", json={"mock_mode": True})

    res_ws = await client.post("/api/workspaces", json={"name": "Stream WS"})
    ws_id = res_ws.json()["id"]
    await client.put(
        f"/api/workspaces/{ws_id}",
        json={"memory_enabled": True, "optimize_enabled": True, "auto_interpret_fs": True},
    )

    response = await client.post(
        "/api/chat/stream",
        json={"workspace_id": ws_id, "message": "Привет, проверь память", "images": [], "files": []},
    )
    assert response.status_code == 200
    content = response.text
    assert "event: chunk" in content
    assert "event: fs_events" in content
    assert "event: done" in content

    # Проверяем, что FsEngine автоматически сохранил цель и заметку из mock-ответа
    mem_res = await client.get(f"/api/workspaces/{ws_id}/memory")
    assert mem_res.status_code == 200
    mem_data = mem_res.json()
    assert mem_data["global_goal"] != ""
    assert len(mem_data["memory"]) == 1

    # Проверяем, что оригинальный контент С ТЕГАМИ сохранён на диске в JSON диалога
    msgs_res = await client.get(f"/api/workspaces/{ws_id}/messages")
    assistant_msg = [m for m in msgs_res.json() if m["role"] == "assistant"][-1]
    assert "<fs_goal>" in assistant_msg["content"]
    assert "<fs_memory" in assistant_msg["content"]
    assert len(assistant_msg["fs_events"]) >= 2

    # Проверяем, что изменения FS записались в системный лог
    logs_res = await client.get("/api/logs")
    logs = logs_res.json()["logs"]
    assert any("[FS-Memory][авто]" in line for line in logs)


@pytest.mark.asyncio
async def test_chat_stream_manual_fs_interpretation(client):
    await client.put("/api/models/config", json={"mock_mode": True})

    res_ws = await client.post("/api/workspaces", json={"name": "Manual FS WS"})
    ws_id = res_ws.json()["id"]
    await client.put(
        f"/api/workspaces/{ws_id}",
        json={"memory_enabled": True, "optimize_enabled": True, "auto_interpret_fs": False},
    )

    response = await client.post(
        "/api/chat/stream",
        json={"workspace_id": ws_id, "message": "Не выполняй автоматически", "images": [], "files": []},
    )
    assert response.status_code == 200

    # Память и цель НЕ должны были измениться автоматически
    mem_before = (await client.get(f"/api/workspaces/{ws_id}/memory")).json()
    assert mem_before["global_goal"] == ""
    assert len(mem_before["memory"]) == 0

    msgs = (await client.get(f"/api/workspaces/{ws_id}/messages")).json()
    assistant_msg = [m for m in msgs if m["role"] == "assistant"][-1]
    assert "<fs_goal>" in assistant_msg["content"]
    assert assistant_msg["fs_events"] == []

    # Запускаем FS-теги вручную через endpoint (используется пунктом меню «...» -> «Выполнить FS теги»)
    exec_res = await client.post(f"/api/workspaces/{ws_id}/messages/{assistant_msg['id']}/execute-fs")
    assert exec_res.status_code == 200
    exec_data = exec_res.json()
    assert exec_data["global_goal"] != ""
    assert len(exec_data["memory"]) == 1
    assert len(exec_data["events"]) >= 2

    # Оригинальный контент сообщения на диске остался нетронутым
    msgs_after = (await client.get(f"/api/workspaces/{ws_id}/messages")).json()
    updated_assistant = [m for m in msgs_after if m["id"] == assistant_msg["id"]][0]
    assert "<fs_goal>" in updated_assistant["content"]
    assert len(updated_assistant["fs_events"]) >= 2

    # И в логе появилась запись о ручном выполнении
    logs = (await client.get("/api/logs")).json()["logs"]
    assert any("[FS-Memory][вручную]" in line for line in logs)


@pytest.mark.asyncio
async def test_chat_abort_endpoint(client):
    res_ws = await client.post("/api/workspaces", json={"name": "Abort WS"})
    ws_id = res_ws.json()["id"]
    res_abort = await client.post(f"/api/chat/abort/{ws_id}")
    assert res_abort.status_code == 200
    assert res_abort.json()["status"] in ["aborted", "not_running"]
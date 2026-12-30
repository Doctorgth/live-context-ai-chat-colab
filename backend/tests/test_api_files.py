import pytest


@pytest.mark.asyncio
async def test_files_list_directory_endpoint(client):
    res = await client.get("/api/files/ls")
    assert res.status_code == 200
    data = res.json()
    assert "current_path" in data
    assert "items" in data
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_files_upload_endpoint(client):
    res_ws = await client.post("/api/workspaces", json={"name": "Проект для Загрузки"})
    ws_id = res_ws.json()["id"]

    # Имулируем отправку текстового файла
    files = [
        ("files", ("test_code.py", b"print('test upload')", "text/x-python"))
    ]

    res = await client.post(f"/api/files/upload/{ws_id}", files=files)
    assert res.status_code == 200
    uploaded = res.json()["uploaded_files"]
    assert len(uploaded) == 1
    assert f"/images/{ws_id}/" in uploaded[0]
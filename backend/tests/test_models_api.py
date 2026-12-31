import pytest


@pytest.mark.asyncio
async def test_models_config_and_drive_endpoints(client, tmp_path):
    res = await client.get("/api/models/status")
    assert res.status_code == 200
    assert res.json()["model_mode"] == "hf_url"
    assert res.json()["cache_type"] == "q8_0"
    assert "fallback_info" in res.json()
    assert res.json()["fallback_info"]["applied"] is False

    res_upd = await client.put(
        "/api/models/config",
        json={
            "model_mode": "hf_url",
            "hf_model_url": "https://huggingface.co/org/repo/resolve/main/test.gguf",
            "n_ctx": 131072,
            "cache_type": "q8_0",
            "flash_attn": True,
            "mock_mode": True,
        },
    )
    assert res_upd.status_code == 200
    assert res_upd.json()["mock_mode"] is True
    assert res_upd.json()["n_ctx"] == 131072
    assert res_upd.json()["cache_type"] == "q8_0"
    assert "test.gguf" in res_upd.json()["hf_model_url"]

    # Проверка подключения Google Drive через API
    fake_drive = tmp_path / "my_drive"
    fake_drive.mkdir()
    res_drive = await client.post("/api/drive/connect", json={"drive_root": str(fake_drive)})
    assert res_drive.status_code == 200
    assert res_drive.json()["connected"] is True
    assert (fake_drive / "live-chat-colab" / "config.json").exists()

    # Проверка глобальных промптов
    res_prompts = await client.get("/api/config/prompts")
    assert res_prompts.status_code == 200
    assert "FS-MEMORY" in res_prompts.json()["memory_system_prompt"]
    assert "FS-OPTIMIZE" in res_prompts.json()["optimize_system_prompt"]

    # Проверка CRUD пресетов System Instructions
    res_list = await client.get("/api/config/system-prompts")
    assert res_list.status_code == 200
    assert len(res_list.json()["presets"]) >= 1

    res_create = await client.post(
        "/api/config/system-prompts",
        json={"name": "Аналитик", "content": "Отвечай таблицами и фактами."},
    )
    assert res_create.status_code == 200
    preset_id = res_create.json()["preset"]["id"]

    res_update = await client.put(
        f"/api/config/system-prompts/{preset_id}",
        json={"name": "Аналитик Pro", "content": "Только факты."},
    )
    assert res_update.status_code == 200
    assert res_update.json()["preset"]["name"] == "Аналитик Pro"

    res_del = await client.delete(f"/api/config/system-prompts/{preset_id}")
    assert res_del.status_code == 200
    assert all(p["id"] != preset_id for p in res_del.json()["presets"])


def test_model_service_hf_parse_and_incomplete_aria2_filtering(tmp_path):
    from app.services.model_service import ModelService
    from app.services.storage_service import storage_service

    svc = ModelService(storage=storage_service, models_dir=tmp_path)
    parsed = svc._parse_hf_repo_and_file(
        "https://huggingface.co/OBLITERATUS/Ornith-1.5-9B-OBLITERATED/resolve/main/Ornith-1.5-9B-OBLITERATED-Q6_K.gguf"
    )
    assert parsed == (
        "OBLITERATUS/Ornith-1.5-9B-OBLITERATED",
        "main",
        "Ornith-1.5-9B-OBLITERATED-Q6_K.gguf",
    )

    # Незавершённая загрузка с .aria2 не должна отображаться в списке готовых моделей
    (tmp_path / "incomplete.gguf").write_bytes(b"123")
    (tmp_path / "incomplete.gguf.aria2").write_bytes(b"ctrl")
    (tmp_path / "ready.gguf").write_bytes(b"GGUF")

    models = svc.list_vm_models()
    assert [m["name"] for m in models] == ["ready.gguf"]


def test_stream_chat_supports_qwen3_sampling_defaults():
    import inspect
    from app.services.model_service import ModelService

    sig = inspect.signature(ModelService.stream_chat)
    assert sig.parameters["top_k"].default == 20
    assert sig.parameters["min_p"].default == 0.0
    assert sig.parameters["presence_penalty"].default == 1.5
    assert sig.parameters["repeat_penalty"].default == 1.0
    assert sig.parameters["max_tokens"].default == 65536

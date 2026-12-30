import json
from app.services.storage_service import storage_service


def test_local_dialogs_json_and_drive_connect_sync(tmp_path):
    # 1. Локальное сохранение диалога
    dialog = {"id": "d-1", "name": "Локальный", "chat_history": []}
    storage_service.save_dialog(dialog)
    local_json = storage_service.local_data_dir / "dialogs" / "d-1.json"
    assert local_json.exists()

    # 2. Подготавливаем "Google Drive" с уже существующей папкой live-chat-colab
    drive_root = tmp_path / "gdrive"
    colab_dir = drive_root / "live-chat-colab"
    (colab_dir / "dialogs").mkdir(parents=True)
    (colab_dir / "config.json").write_text(
        json.dumps({"hf_model_url": "https://huggingface.co/test/model.gguf", "model_mode": "hf_url"}),
        encoding="utf-8",
    )
    (colab_dir / "dialogs" / "drive-1.json").write_text(
        json.dumps({"id": "drive-1", "name": "С диска", "chat_history": []}),
        encoding="utf-8",
    )

    res = storage_service.connect_drive(str(drive_root))
    assert res["connected"] is True
    assert res["found_existing"] is True
    assert res["dialogs_count"] == 1

    # Проверяем, что активное хранилище переключилось на Drive
    cfg = storage_service.load_config()
    assert cfg["hf_model_url"] == "https://huggingface.co/test/model.gguf"
    dialogs = storage_service.list_dialogs()
    assert [d["id"] for d in dialogs] == ["drive-1"]

    # 3. Отключаемся от Drive — возвращаемся к локальным диалогам
    storage_service.disconnect_drive()
    local_dialogs = storage_service.list_dialogs()
    assert [d["id"] for d in local_dialogs] == ["d-1"]

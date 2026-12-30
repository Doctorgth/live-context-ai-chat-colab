import pytest
from app.services.file_service import FileService


@pytest.mark.asyncio
async def test_file_service_list_and_read(tmp_path):
    service = FileService()
    sub_dir = tmp_path / "subdir"
    sub_dir.mkdir()
    py_file = tmp_path / "script.py"
    py_file.write_text("print('hello')", encoding="utf-8")
    gguf_file = tmp_path / "qwen.gguf"
    gguf_file.write_bytes(b"GGUF")

    items = await service.list_directory(str(tmp_path))
    by_name = {i["name"]: i for i in items}

    assert by_name["subdir"]["is_dir"] is True
    assert by_name["qwen.gguf"]["is_model"] is True
    assert by_name["script.py"]["is_readable"] is True

    res = await service.read_file(str(py_file))
    assert "print('hello')" in res
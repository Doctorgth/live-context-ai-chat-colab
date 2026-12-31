import pytest
from app.services.context_builder import ContextBuilder


@pytest.mark.asyncio
async def test_context_builder_memory_and_optimize():
    builder = ContextBuilder()

    dialog = {
        "system_prompt": "Ты — ассистент.",
        "always_append_message": "Будь краток.",
        "context_depth": 10,
        "memory_enabled": True,
        "optimize_enabled": True,
        "ignore_pinned_messages": False,
        "ignore_user_messages": False,
        "ignore_ai_messages": False,
        "global_goal": "Тестирование памяти",
        "memory": [{"id": 1, "content": "Факт 1"}],
        "chat_history": [
            {"id": 10, "role": "user", "content": "Привет", "is_important": False, "images": []},
            {"id": 11, "role": "assistant", "content": "Здравствуй", "is_important": False, "images": []},
        ],
    }

    ctx = await builder.build(dialog, "Новый вопрос", current_msg_id=12)

    assert "Ты — ассистент." in ctx["system_instruction"]
    assert "FS-MEMORY" in ctx["system_instruction"]
    assert "Тестирование памяти" in ctx["system_instruction"]
    assert "[MEMORY ID: 1]\nФакт 1" in ctx["system_instruction"]
    assert "FS-OPTIMIZE" in ctx["system_instruction"]

    assert ctx["chat_history"][0]["content"].startswith("<fs_num id=10>")
    assert ctx["chat_history"][1]["content"].startswith("<fs_num id=11>")
    assert ctx["current_text"].startswith("<fs_num id=12>")
    assert "Будь краток." in ctx["current_text"]


@pytest.mark.asyncio
async def test_context_builder_depth_and_pinned():
    builder = ContextBuilder()

    dialog = {
        "system_prompt": "Sys",
        "context_depth": 2,
        "memory_enabled": False,
        "optimize_enabled": False,
        "ignore_pinned_messages": False,
        "ignore_user_messages": False,
        "ignore_ai_messages": False,
        "chat_history": [
            {"id": 1, "role": "user", "content": "Pinned", "is_important": True, "images": []},
            {"id": 2, "role": "user", "content": "Old 2", "is_important": False, "images": []},
            {"id": 3, "role": "assistant", "content": "Old 3", "is_important": False, "images": []},
            {"id": 4, "role": "user", "content": "Recent 4", "is_important": False, "images": []},
            {"id": 5, "role": "assistant", "content": "Recent 5", "is_important": False, "images": []},
        ],
    }

    ctx = await builder.build(dialog, "Current")
    ids = [m["id"] for m in ctx["chat_history"]]
    assert ids == [1, 4, 5]


@pytest.mark.asyncio
async def test_context_builder_strips_fs_control_tags_from_assistant_history_only():
    builder = ContextBuilder()
    dialog = {
        "system_prompt": "Sys",
        "context_depth": 10,
        "memory_enabled": True,
        "optimize_enabled": True,
        "chat_history": [
            {
                "id": 1,
                "role": "user",
                "content": "Пример <fs_memory action=\"add\">оставить у пользователя</fs_memory> и <custom>тег</custom>",
                "is_important": False,
                "images": [],
            },
            {
                "id": 2,
                "role": "assistant",
                "content": "Ответ модели.\n<fs_goal>Цель</fs_goal>\n<fs_memory action=\"add\">Заметка</fs_memory>\n<fs_delete_message id=1 />\n<custom_tag>Сохранить</custom_tag>",
                "is_important": False,
                "images": [],
            },
            {
                "id": 3,
                "role": "assistant",
                "content": '<fs_memory action="add">Только служебный тег</fs_memory>',
                "is_important": False,
                "images": [],
            },
        ],
    }

    ctx = await builder.build(dialog, "Новый вопрос", current_msg_id=4)
    # Сообщение #3 после вырезания стало пустым — не должно попадать в контекст модели
    ids = [m["id"] for m in ctx["chat_history"]]
    assert ids == [1, 2]

    user_content = ctx["chat_history"][0]["content"]
    assert "<fs_memory" in user_content
    assert "<custom>тег</custom>" in user_content

    assistant_content = ctx["chat_history"][1]["content"]
    assert assistant_content.startswith("<fs_num id=2>")
    assert "Ответ модели." in assistant_content
    assert "<fs_goal>" not in assistant_content
    assert "<fs_memory" not in assistant_content
    assert "<fs_delete_message" not in assistant_content
    assert "<custom_tag>Сохранить</custom_tag>" in assistant_content


@pytest.mark.asyncio
async def test_context_builder_strips_thinking_from_assistant_history():
    builder = ContextBuilder()
    dialog = {
        "system_prompt": "Sys",
        "context_depth": 10,
        "memory_enabled": False,
        "optimize_enabled": False,
        "chat_history": [
            {
                "id": 1,
                "role": "assistant",
                "content": "Internal reasoning\n</think>\n\nЧистый ответ 1",
                "is_important": False,
                "images": [],
            },
            {
                "id": 2,
                "role": "assistant",
                "content": "<think>Hidden chain</think>\nЧистый ответ 2",
                "is_important": False,
                "images": [],
            },
        ],
    }

    ctx = await builder.build(dialog, "Дальше")
    assert ctx["chat_history"][0]["content"] == "Чистый ответ 1"
    assert ctx["chat_history"][1]["content"] == "Чистый ответ 2"


@pytest.mark.asyncio
async def test_context_builder_applies_thinking_level():
    builder = ContextBuilder()
    dialog = {
        "system_prompt": "Sys",
        "context_depth": 10,
        "thinking_level": "off",
        "chat_history": [],
    }
    ctx = await builder.build(dialog, "Привет")
    assert "/no_think" in ctx["system_instruction"]
    assert "/no_think" in ctx["current_text"]
    assert ctx["thinking_level"] == "off"
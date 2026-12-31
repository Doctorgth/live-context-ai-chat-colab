from app.core.fs_engine import FsEngine


def test_fs_goal_and_memory_commands():
    engine = FsEngine()
    dialog = {
        "global_goal": "",
        "next_memory_id": 1,
        "memory": [],
        "chat_history": [],
    }

    text = """
Вот ответ пользователю.
<fs_goal>Сделать интерфейс для Colab без туннелирования</fs_goal>
<fs_memory action="add">Модель грузится в VM, конфиг на Google Drive</fs_memory>
<fs_memory action="add">Временная гипотеза</fs_memory>
"""
    summary = engine.execute_on_dialog(text, dialog, allow_memory=True, allow_optimize=False)
    assert summary.goal_updated is True
    assert dialog["global_goal"] == "Сделать интерфейс для Colab без туннелирования"
    assert len(dialog["memory"]) == 2
    assert dialog["memory"][0]["id"] == 1
    assert dialog["memory"][1]["id"] == 2
    assert dialog["next_memory_id"] == 3

    # Редактирование #1 и удаление #2
    text2 = """
<fs_memory action="edit" id="1">Модель грузится в backend/models, конфиг в live-chat-colab</fs_memory>
<fs_memory action="delete" id="2" />
"""
    summary2 = engine.execute_on_dialog(text2, dialog, allow_memory=True, allow_optimize=False)
    assert summary2.memory_changed is True
    assert len(dialog["memory"]) == 1
    assert dialog["memory"][0]["id"] == 1
    assert "live-chat-colab" in dialog["memory"][0]["content"]

    # Новая запись должна получить id=3 (не переиспользует 2)
    summary3 = engine.execute_on_dialog('<fs_memory action="add">Третий факт</fs_memory>', dialog)
    assert dialog["memory"][1]["id"] == 3
    assert len(summary3.events) == 1


def test_fs_optimize_delete_user_and_assistant_messages():
    engine = FsEngine()
    dialog = {
        "global_goal": "",
        "next_memory_id": 1,
        "memory": [],
        "chat_history": [
            {"id": 1, "role": "user", "content": "Привет, мусорный вопрос"},
            {"id": 2, "role": "assistant", "content": "Старый ответ"},
            {"id": 3, "role": "user", "content": "Актуальный вопрос"},
        ],
    }

    # Проверка unquoted id=1 и quoted id="2"
    text = """
<fs_delete_message id=1 />
<fs_delete_message id="2" />
"""
    summary = engine.execute_on_dialog(text, dialog, allow_memory=False, allow_optimize=True)
    assert summary.deleted_message_ids == [1, 2]
    assert len(dialog["chat_history"]) == 1
    assert dialog["chat_history"][0]["id"] == 3


def test_strip_fs_control_tags_preserves_other_tags():
    raw = (
        "Привет!\n"
        "<fs_goal>Сделать релиз</fs_goal>\n"
        '<fs_memory action="add">Факт</fs_memory>\n'
        '<fs_memory action="delete" id="2" />\n'
        "<fs_delete_message id=5 />\n"
        "<custom_tag attr='1'>Оставить</custom_tag>\n"
        "<fs_code lang='python'>print(1)</fs_code>"
    )
    cleaned = FsEngine.strip_fs_control_tags(raw)
    assert "Привет!" in cleaned
    assert "<fs_goal>" not in cleaned
    assert "<fs_memory" not in cleaned
    assert "<fs_delete_message" not in cleaned
    assert "<custom_tag attr='1'>Оставить</custom_tag>" in cleaned
    assert "<fs_code lang='python'>print(1)</fs_code>" in cleaned


def test_events_to_log_entries():
    engine = FsEngine()
    dialog = {"global_goal": "", "next_memory_id": 1, "memory": [], "chat_history": [{"id": 1, "role": "user", "content": "x"}]}
    summary = engine.execute_on_dialog(
        '<fs_goal>Цель</fs_goal><fs_memory action="add">Заметка</fs_memory><fs_delete_message id=1 />',
        dialog,
        allow_memory=True,
        allow_optimize=True,
    )
    logs = FsEngine.events_to_log_entries(summary.events, source="авто")
    assert len(logs) == 3
    assert any("[FS-Memory][авто]" in line and "цель" in line.lower() for line in logs)
    assert any("[FS-Memory][авто]" in line and "#1" in line for line in logs)
    assert any("[FS-Optimize][авто]" in line and "#1" in line for line in logs)


def test_strip_thinking_tags_and_ignore_fs_commands_inside_thinking():
    raw_close_only = (
        'Maybe I should call <fs_goal>Неверная цель</fs_goal> or <fs_memory action="add">мусор</fs_memory>\n'
        '</think>\n\n'
        'Обычный ответ.\n<fs_goal>Верная цель</fs_goal>'
    )
    assert FsEngine.strip_thinking_tags(raw_close_only) == 'Обычный ответ.\n<fs_goal>Верная цель</fs_goal>'

    dialog = {"global_goal": "", "next_memory_id": 1, "memory": [], "chat_history": []}
    engine = FsEngine()
    engine.execute_on_dialog(raw_close_only, dialog, allow_memory=True, allow_optimize=False)
    assert dialog["global_goal"] == "Верная цель"
    assert dialog["memory"] == []


def test_repetition_loop_detector():
    from app.services.model_service import ModelService

    normal = "Вот хороший ответ. " * 20
    assert ModelService._detect_repetition_loop(normal) is False

    loop_unit = "- The .text node: 8 bytes. Header 4 bytes size, 4 byte name. Name is ASCII. Checking integrity section offset now.\n"
    looped = "Intro\n" + (loop_unit * 4)
    assert ModelService._detect_repetition_loop(looped) is True

# live-context-ai-chat-colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Doctorgth/live-context-ai-chat-colab/blob/main/Live_Chat_Colab.ipynb)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Поддержать](https://img.shields.io/badge/Boosty-Support-orange.svg)](https://boosty.to/doctorgth)

[English](README.md) | **Русский**

Веб-интерфейс для локальных LLM (`.gguf`), запускаемый **прямо внутри Google Colab** без туннелирования, либо локально на ПК для предпросмотра.

---

## Быстрый старт в Google Colab (в 1 клик)

Откройте **[Live_Chat_Colab.ipynb в Google Colab](https://colab.research.google.com/github/Doctorgth/live-context-ai-chat-colab/blob/main/Live_Chat_Colab.ipynb)** и запустите ячейку:
1. Через `git sparse-checkout` скачиваются **только `backend/` и уже собранный `frontend/dist/`** (исходный код фронтенда и Node.js в Colab не нужны).
2. Устанавливаются зависимости бэкенда и `llama-cpp-python` (с поддержкой CUDA и Flash Attention при наличии GPU).
3. Сайт открывается прямо в окне Colab в максимально безрамочном режиме (~88–90% высоты экрана, без полноэкранного режима).

---

## Основные возможности

1. **Работа без API-ключей и туннелей:**
   - В Colab интерфейс открывается через `serve_kernel_port_as_iframe` (`colab_start.py`).
2. **Загрузка моделей с HuggingFace или с диска:**
   - **Ссылка HuggingFace** — скачивание `.gguf` в виртуалку Colab (`backend/models/`) с прогресс-баром, скоростью и отменой; ссылка сохраняется в `config.json`.
   - **Модель на диске** — выбор локального файла на диске или Google Диске.
   - **Режим предпросмотра (Mock LLM)** — проверка интерфейса, памяти и оптимизации без GPU.
   - Встроенная **справка с примером формата ссылки HuggingFace** и пояснениями параметров.
3. **Большой контекст (до 128k) и автоподстройка VRAM → ОЗУ:**
   - Пресеты в 1 клик: `8k (Быстрый)`, `32k (Оптимум)`, `128k (Максимум)`, квантование кэша (`Q4_0` / `Q8_0` / `FP16`) и `Flash Attn`.
   - Если запрошенный контекст не помещается в видеопамять, система автоматически переносит KV-кэш в ОЗУ (`offload_kqv=False`), оставляя модель на GPU, и показывает уведомление в интерфейсе.
4. **Интеграция Google Диска:**
   - Без Диска диалоги хранятся локально в `backend/data/dialogs/*.json`.
   - При подключении Диска используется папка `<Drive>/live-chat-colab/` (`config.json`, `dialogs/*.json`, `theme.json`, `logs.json`).
5. **Режимы FS управления контекстом:**
   - **Память (`memory_enabled`)** — модель видит глобальную цель и заметки, может обновлять цель (`<fs_goal>`) и заметки (`<fs_memory action="add|edit|delete">`). Есть отдельная вкладка **«Память»** в правой панели.
   - **Оптимизация диалога (`optimize_enabled`)** — к сообщениям добавляется `<fs_num id=N>`, модель может удалять устаревшие сообщения как свои, так и пользователя (`<fs_delete_message id=N />`).
   - **Автоматическая интерпретация (`auto_interpret_fs`)** — при включении FS-теги исполняются сразу, скрываются из чата, а под ответом появляется компактная строка-сводка; при выключении теги видны в чате и выполняются вручную через меню `...` (**«Выполнить FS теги»**).
   - **Оригинал ответа модели с тегами всегда сохраняется в JSON диалога**, а при сборке контекста из прошлых ответов модели вырезаются только управляющие FS-теги (остальные теги сохраняются). Все действия FS пишутся в **Лог событий**.
6. **Пресеты System Instructions (как в Google AI Studio):**
   - Выбор готового системного промпта из выпадающего списка, создание, обновление и удаление пресетов (сохраняются в `config.json`).
7. **Управление историей и темы:**
   - Редактирование, удаление, закрепление, регенерация, поиск по истории, меню `...` (**Copy as text**, **Копировать как Markdown**).
   - Светлая тема по умолчанию, тёмная и кастомная фиолетовая тема (сохраняются в `theme.json`).

---

## Локальный предпросмотр (Windows)

- `install.bat` — первичная установка (`.venv`, зависимости Python/Node, первая сборка `frontend/dist`).
- `run.bat` — быстрая пересборка `frontend/dist` (без `pip install`) и запуск сайта (`run.bat --no-build` пропускает сборку).
- `build_frontend.bat` — только пересборка `frontend/dist`.
- `run_all_tests.bat` — прогон всех тестов бэкенда (`pytest`) и фронтенда (`vitest`) (отдельно: `run_backend_tests.bat` / `run_web_tests.bat`).

---

## Ссылки и лицензия

- Репозиторий: [Doctorgth/live-context-ai-chat-colab](https://github.com/Doctorgth/live-context-ai-chat-colab)
- Поддержать автора: [Boosty](https://boosty.to/doctorgth)
- Лицензия: [Apache 2.0](LICENSE)
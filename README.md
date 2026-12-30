# live-context-ai-chat-colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Doctorgth/live-context-ai-chat-colab/blob/main/Live_Chat_Colab.ipynb)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Boosty](https://img.shields.io/badge/Support-Boosty-orange.svg)](https://boosty.to/doctorgth)

**English** | [Русский](README_ru.md)

Web UI for local LLMs (`.gguf`) running **directly inside Google Colab** without tunneling, or locally on Windows/Linux for preview.

---

## Quick Start in Google Colab (1 click)

Click **[Open In Colab](https://colab.research.google.com/github/Doctorgth/live-context-ai-chat-colab/blob/main/Live_Chat_Colab.ipynb)** and run the cell:
1. Uses `git sparse-checkout` to fetch **only `backend/` and the prebuilt `frontend/dist/`** (no frontend source code or Node.js required in Colab).
2. Installs backend dependencies and `llama-cpp-python` (with CUDA & Flash Attention when a GPU is detected).
3. Launches the web UI directly inside the Colab output frame in a nearly frameless layout (~88–90% viewport height, no fullscreen API).

---

## Key Features

1. **No API Keys & No Tunneling:**
   - Served via `google.colab.output.serve_kernel_port_as_iframe` (`colab_start.py`).
2. **HuggingFace Direct Download & Local Disk Models:**
   - **HuggingFace URL mode**: downloads `.gguf` into Colab VM (`backend/models/`) with live progress bar, speed & cancel; URL is saved in `config.json`.
   - **Disk path mode**: pick any model from local disk or Google Drive.
   - **Mock LLM Preview mode**: test the full UI, FS-Memory, and FS-Optimize locally without a GPU.
   - Built-in **Model URL format & setup guide** right inside the model panel.
3. **Long Context (up to 128k) & Automatic VRAM → RAM Fallback:**
   - One-click context presets (`8k`, `32k`, `128k`), KV cache quantization (`Q4_0` / `Q8_0` / `FP16`), and `Flash Attn`.
   - Automatic fallback during load: if the requested context doesn't fit in VRAM, the KV cache moves to RAM (`offload_kqv=False`) while keeping the model on GPU (with a visible notice in the UI).
4. **Google Drive Sync:**
   - Without Drive: dialogs are stored locally in `backend/data/dialogs/*.json`.
   - With Drive connected: uses `<Drive>/live-chat-colab/` for `config.json`, `dialogs/*.json`, `theme.json`, and `logs.json`.
5. **FS Context Management Modes:**
   - **Memory (`memory_enabled`)**: lets the model set/update the global goal (`<fs_goal>`) and memory notes (`<fs_memory action="add|edit|delete">`). Includes a dedicated **Memory** tab in the right sidebar.
   - **Dialog Optimization (`optimize_enabled`)**: prefixes messages with `<fs_num id=N>` and lets the model delete obsolete messages from both user and assistant (`<fs_delete_message id=N />`).
   - **Auto-interpretation (`auto_interpret_fs`)**: when ON, FS tags execute immediately, their contents are hidden from the chat, and a compact summary appears below the reply. When OFF, tags stay visible and can be executed manually via the `...` menu (**Execute FS tags**).
   - **Original replies preserved on disk**, while past control tags are stripped when rebuilding context for the model (other custom tags stay intact). All FS changes are recorded in the **Event Log**.
6. **System Instructions Presets (Google AI Studio style):**
   - Create, select, update, and delete reusable System Instructions presets saved in `config.json`.
7. **History Management & Themes:**
   - Edit, delete, pin, regenerate, search history, `...` menu (**Copy as text**, **Copy as Markdown**).
   - Default **Light** theme, **Dark** theme, and a **Custom** purple theme (saved in `theme.json`).

---

## Local Preview (Windows)

- `install.bat` — first-time setup (creates `.venv`, installs Python/Node deps, builds `frontend/dist`).
- `run.bat` — quickly rebuilds `frontend/dist` (no `pip install`) and starts the local server (`run.bat --no-build` skips build).
- `build_frontend.bat` — rebuilds only `frontend/dist`.
- `run_all_tests.bat` — runs backend (`pytest`) and frontend (`vitest`) tests (`run_backend_tests.bat` / `run_web_tests.bat` separately).

---

## Links & License

- Repository: [Doctorgth/live-context-ai-chat-colab](https://github.com/Doctorgth/live-context-ai-chat-colab)
- Support: [Boosty](https://boosty.to/doctorgth)
- License: [Apache 2.0](LICENSE)
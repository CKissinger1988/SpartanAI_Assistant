# SpartanAI Architecture

## Overview
SpartanAI is a monolithic Python application utilizing a PyQt6-based frontend and an asynchronous agent-driven backend.

### Project Structure
```text
C:\GitHub\SpartanAI_Assistant\
├── src/
│   ├── frontend/         # PyQt6 UI Widget, System Tray, Hotkeys
│   ├── backend/          # Agent orchestration, FastAPI / WebSockets
│   ├── core/             # AI Providers (Local/Remote), Memory, Prompts
│   └── plugins/          # OS, Web, Tor, Hardware integrations
├── docs/                 # Documentation
├── memory/               # Local SQLite / Vector DB storage
├── requirements.txt      # Python dependencies
└── main.py               # Application Entrypoint
```

## System Components

### 1. Frontend (Terminal Widget)
- Built with **PyQt6**.
- **Borderless & Frameless**: Styled to look like a modern terminal (like Spotlight or Raycast).
- **Global Hotkey**: Uses `keyboard` or `pynput` to listen for a global hotkey (e.g., `Alt+Space`) to toggle visibility.
- **Voice UI**: Visual indicator for STT (Speech-to-Text) listening and TTS (Text-to-Speech) speaking.

### 2. The Agent Core (`src/core`)
- **LLM Router**: A unified interface to route queries to `Ollama`, `LM Studio`, `OpenAI`, or `Anthropic`.
- **Memory (RAG)**: Stores conversations and user preferences locally using `chromadb`.
- **ReAct Loop**: An agent loop that uses tools.

### 3. Capabilities / Plugins (`src/plugins`)
- **OS Control**: `pywin32` for Windows API, `subprocess` for PowerShell.
- **App Control**: `pyautogui` for mouse/keyboard, `uiautomation` for inspecting UI trees.
- **Web Browsing**: `playwright` for autonomous browsing.
- **Network / Tor**: `stem` for Tor control port, `requests[socks]` for routing traffic through local Tor proxy.
- **Voice**: `SpeechRecognition` + `Whisper` (STT), `edge-tts` or `pyttsx3` (TTS).

### 4. Setup & Configuration
- First run wizard sets up the assistant's name, preferred LLM (Local vs Remote), voice persona, and requests Administrator privileges.
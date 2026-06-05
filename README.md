# SpartanAI Assistant

SpartanAI is an ultra-privileged, hardware-integrated AI terminal chat widget designed specifically for Windows. It acts as an autonomous OS-level agent capable of executing complex user intents, managing software, browsing the web securely, and interacting with local or remote language models.

## Core Features

1. **Terminal Chat Widget**: A transparent, frameless, keyboard-accessible widget (Win+Space) on the Windows desktop.
2. **LLM Agnostic**: Seamlessly switch between local models (Ollama, LM Studio) and remote APIs (OpenAI, Anthropic, Gemini).
3. **OS Hardware Integration**: Deep access to Windows via PowerShell, Win32 APIs, and system-level automation to control hardware, networks, and services.
4. **Autonomous Execution**: Capable of creating plans and executing them across the OS, internet, and installed software.
5. **Dynamic Personas & Voice**: Text-to-Speech (TTS) and Speech-to-Text (STT) capabilities with multiple voice models and configurable personalities (including a custom wake-word/name).
6. **Software & GUI Automation**: Full control over installed applications via PyAutoGUI, UI Automation, and direct process management.
7. **Browser Control**: Integrated Playwright engine for navigating the web, extracting information, and performing automated web tasks.
8. **Proton & Tor Integration**: Native capabilities to route traffic through the Tor network, manage Proton services, and maintain operational security.
9. **Continuous Learning (RAG)**: A persistent vector-based memory system that learns from user interactions, storing preferences, context, and successful workflows.
10. **IDE Integration**: Integrations and MCP (Model Context Protocol) servers for Cursor, Windsurf, and VS Code.

## Architecture

* **Backend**: Python 3.12+ (FastAPI / Agent Loop)
* **Frontend UI**: PyQt6 / PySide6 for native Windows widget capabilities.
* **Agent Framework**: LangChain / Custom ReAct Loop.
* **Memory**: ChromaDB / SQLite.
* **Automation**: Playwright, PyAutoGUI, PyWin32.

Please refer to `docs/ARCHITECTURE.md` for technical implementation details.
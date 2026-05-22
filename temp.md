# JARVIS — AI Desktop Assistant Implementation Plan

> A production-level, futuristic AI desktop assistant inspired by Iron Man, built with Python.

---

## Executive Summary

JARVIS is a modular, plugin-based AI desktop assistant with a cinematic holographic-style UI, advanced voice interaction, computer vision, and smart desktop automation. The system uses a **FastAPI backend** with WebSocket real-time communication, a **PyQt6 frontend** with Iron Man-inspired glassmorphism UI, and **Gemini API** as the core AI brain.

Given the massive scope (~80+ features), this plan adopts a **6-phase incremental delivery** approach, with each phase producing a fully functional product that builds upon the previous one.

---

## User Review Required

> [!IMPORTANT]
> **Phased Delivery**: This project contains 80+ features. Building everything at once is impractical. The plan proposes 6 phases, with **Phase 1 (Core Foundation)** delivering a fully functional voice-controlled AI assistant with the cinematic UI in the first sprint. Please confirm if this phased approach works.

> [!IMPORTANT]
> **Gemini API Key**: The plan uses Google Gemini as the primary AI brain. You will need a `GOOGLE_API_KEY` with access to `gemini-2.5-flash` or `gemini-2.5-pro`. Please confirm you have this.

> [!WARNING]
> **Hardware Requirements**: Computer Vision features (Phase 3) require a webcam. GPU acceleration is optional but recommended for YOLO/PyTorch inference. The system will gracefully degrade to CPU-only mode.

> [!IMPORTANT]
> **Database Choice**: The plan uses **SQLite** for Phase 1 (zero-config, portable) and migrates to **MySQL** in Phase 4 (multi-user/production). Please confirm if you want MySQL from day one instead.

---

## Open Questions

1. **ElevenLabs vs Coqui TTS**: ElevenLabs provides superior voice quality but requires an API key and internet. Coqui TTS (now XTTS v2) runs locally and is free. Which do you prefer for Phase 1? (Plan defaults to **edge-tts** for zero-config, with ElevenLabs as an optional plugin)

2. **Picovoice Access Key**: Wake-word detection ("Hey Jarvis") uses Picovoice Porcupine, which requires a free access key from [console.picovoice.ai](https://console.picovoice.ai/). Do you have one, or should we use a simpler keyword-spotting fallback?

3. **IoT/Smart Home**: Phase 6 includes IoT integration. Do you have specific smart home devices (e.g., Philips Hue, TP-Link, Home Assistant)? This affects which protocols we implement.

4. **Scope Prioritization**: Should I build **all 6 phases sequentially**, or would you prefer I focus on **Phase 1 + Phase 2** first and iterate based on feedback?

---

## Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| **Language** | Python 3.12+ | Primary language per requirements |
| **Backend** | FastAPI + Uvicorn | Async-first, WebSocket support, OpenAPI docs |
| **Frontend** | PyQt6 + Custom QSS | Native performance, cross-platform, custom painting for holographic effects |
| **AI Brain** | Google Gemini API (gemini-2.5-flash) | Function calling, multimodal, fast |
| **Speech Recognition** | OpenAI Whisper (whisper.cpp via faster-whisper) | Local, accurate, privacy-preserving |
| **Wake Word** | Picovoice Porcupine | Low-latency, low-CPU keyword spotting |
| **TTS** | edge-tts (default) / ElevenLabs (optional) | Zero-config default, premium optional |
| **Vision** | OpenCV + MediaPipe + Ultralytics YOLO | Industry standard, real-time capable |
| **Database** | SQLite (Phase 1-3) → MySQL (Phase 4+) | Progressive complexity |
| **ORM** | SQLAlchemy 2.0 + Alembic | Async support, migrations |
| **Real-time** | WebSockets (FastAPI native) | Bidirectional streaming |
| **Task Queue** | asyncio + ThreadPoolExecutor | Background workers without extra infra |
| **Caching** | In-memory LRU (Phase 1) → Redis (Phase 4+) | Progressive scaling |
| **Containerization** | Docker + Docker Compose | Reproducible deployments |
| **CI/CD** | GitHub Actions | Automated testing and builds |

---

## Project Architecture

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph Frontend["🖥️ PyQt6 Frontend"]
        UI[Holographic UI]
        Visualizer[Audio Visualizer]
        Dashboard[AI Dashboard]
        Widgets[Interactive Widgets]
    end

    subgraph Gateway["🌐 API Gateway"]
        WS[WebSocket Server]
        REST[REST API]
        Auth[Auth Middleware]
    end

    subgraph Core["🧠 AI Core"]
        Orchestrator[AI Orchestrator]
        NLU[NLU Engine]
        Memory[AI Memory]
        Context[Context Manager]
    end

    subgraph Voice["🎤 Voice Pipeline"]
        WakeWord[Wake Word Detector]
        STT[Speech-to-Text]
        TTS[Text-to-Speech]
        VAD[Voice Activity Detection]
    end

    subgraph Vision["👁️ Vision Pipeline"]
        FaceRec[Face Recognition]
        Emotion[Emotion Detection]
        Gesture[Gesture Control]
        ObjectDet[Object Detection]
    end

    subgraph Automation["⚙️ Desktop Automation"]
        AppLauncher[App Launcher]
        OSControl[OS Control]
        FileManager[File Manager]
        BrowserAuto[Browser Automation]
    end

    subgraph Plugins["🔌 Plugin System"]
        Weather[Weather Plugin]
        Calendar[Calendar Plugin]
        Email[Email Plugin]
        Music[Music Plugin]
        News[News Plugin]
        Custom[Custom Plugins]
    end

    subgraph Data["💾 Data Layer"]
        DB[(Database)]
        Cache[Cache]
        FileStore[Encrypted File Store]
    end

    Frontend <-->|WebSocket| Gateway
    Gateway --> Core
    Core --> Voice
    Core --> Vision
    Core --> Automation
    Core --> Plugins
    Core --> Data
```

### Layered Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                           │
│  PyQt6 UI │ Holographic Widgets │ Audio Visualizer │ Dashboard  │
├─────────────────────────────────────────────────────────────────┤
│                    COMMUNICATION LAYER                          │
│  WebSocket Client │ REST Client │ Event Emitter │ State Sync   │
├─────────────────────────────────────────────────────────────────┤
│                    API GATEWAY LAYER                            │
│  FastAPI │ WebSocket Server │ JWT Auth │ Rate Limiting          │
├─────────────────────────────────────────────────────────────────┤
│                    ORCHESTRATION LAYER                          │
│  AI Orchestrator │ Intent Router │ Context Manager │ Pipeline   │
├─────────────────────────────────────────────────────────────────┤
│                    SERVICE LAYER                                │
│  Voice Service │ Vision Service │ Automation Service │ Plugins  │
├─────────────────────────────────────────────────────────────────┤
│                    AI/ML LAYER                                  │
│  Gemini API │ Whisper │ YOLO │ MediaPipe │ TTS Engine           │
├─────────────────────────────────────────────────────────────────┤
│                    DATA LAYER                                   │
│  SQLAlchemy │ Migrations │ Cache │ Encrypted Storage            │
├─────────────────────────────────────────────────────────────────┤
│                    INFRASTRUCTURE LAYER                         │
│  Docker │ Logging │ Config │ Health Checks │ Background Workers │
└─────────────────────────────────────────────────────────────────┘
```

---

## Folder Structure

```
d:\python\JARVIS\
├── 📄 README.md
├── 📄 LICENSE
├── 📄 pyproject.toml                    # Project metadata & dependencies
├── 📄 requirements.txt                  # Pip dependencies
├── 📄 requirements-dev.txt              # Dev/test dependencies
├── 📄 .env.example                      # Environment variable template
├── 📄 .gitignore
├── 📄 Dockerfile
├── 📄 docker-compose.yml
├── 📄 Makefile                          # Common dev commands
├── 📄 alembic.ini                       # Database migration config
│
├── 📁 config/
│   ├── 📄 __init__.py
│   ├── 📄 settings.py                   # Pydantic Settings (env-based config)
│   ├── 📄 constants.py                  # App-wide constants
│   └── 📄 logging_config.py             # Structured logging setup
│
├── 📁 jarvis/                           # Main application package
│   ├── 📄 __init__.py
│   ├── 📄 app.py                        # FastAPI application factory
│   ├── 📄 main.py                       # Entry point (starts backend + frontend)
│   │
│   ├── 📁 api/                          # API Gateway Layer
│   │   ├── 📄 __init__.py
│   │   ├── 📄 dependencies.py           # FastAPI dependency injection
│   │   ├── 📁 routes/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 chat.py               # Chat REST endpoints
│   │   │   ├── 📄 voice.py              # Voice control endpoints
│   │   │   ├── 📄 vision.py             # Vision AI endpoints
│   │   │   ├── 📄 automation.py         # Desktop automation endpoints
│   │   │   ├── 📄 system.py             # System monitoring endpoints
│   │   │   ├── 📄 plugins.py            # Plugin management endpoints
│   │   │   └── 📄 auth.py               # Authentication endpoints
│   │   ├── 📁 websocket/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 manager.py            # WebSocket connection manager
│   │   │   ├── 📄 handlers.py           # WebSocket message handlers
│   │   │   └── 📄 events.py             # WebSocket event definitions
│   │   └── 📁 middleware/
│   │       ├── 📄 __init__.py
│   │       ├── 📄 auth.py               # JWT authentication
│   │       ├── 📄 rate_limiter.py        # Rate limiting
│   │       └── 📄 cors.py               # CORS configuration
│   │
│   ├── 📁 core/                         # AI Orchestration Layer
│   │   ├── 📄 __init__.py
│   │   ├── 📄 orchestrator.py           # Main AI orchestration engine
│   │   ├── 📄 intent_router.py          # Intent classification & routing
│   │   ├── 📄 context_manager.py        # Conversation context & state
│   │   ├── 📄 memory.py                 # AI memory system (short/long term)
│   │   ├── 📄 personality.py            # JARVIS personality & response style
│   │   └── 📄 pipeline.py              # Request processing pipeline
│   │
│   ├── 📁 services/                     # Service Layer
│   │   ├── 📄 __init__.py
│   │   ├── 📁 voice/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 wake_word.py          # Porcupine wake word detection
│   │   │   ├── 📄 speech_to_text.py     # Whisper STT engine
│   │   │   ├── 📄 text_to_speech.py     # TTS engine (edge-tts/ElevenLabs)
│   │   │   ├── 📄 voice_activity.py     # Voice activity detection
│   │   │   └── 📄 audio_utils.py        # Audio processing utilities
│   │   ├── 📁 vision/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 camera.py             # Camera management
│   │   │   ├── 📄 face_recognition.py   # Face detection & recognition
│   │   │   ├── 📄 emotion_detection.py  # Facial emotion analysis
│   │   │   ├── 📄 gesture_control.py    # Hand gesture recognition
│   │   │   ├── 📄 object_detection.py   # YOLO object detection
│   │   │   ├── 📄 ocr.py               # OCR text recognition
│   │   │   └── 📄 screen_analysis.py    # Screenshot/screen understanding
│   │   ├── 📁 automation/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 app_launcher.py       # Application launcher
│   │   │   ├── 📄 os_control.py         # OS settings control
│   │   │   ├── 📄 file_manager.py       # File search & management
│   │   │   ├── 📄 browser_automation.py # Browser control
│   │   │   ├── 📄 clipboard_manager.py  # Clipboard AI
│   │   │   ├── 📄 terminal.py           # Voice-controlled terminal
│   │   │   └── 📄 script_executor.py    # Custom script execution
│   │   ├── 📁 ai/
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 gemini_client.py      # Gemini API integration
│   │   │   ├── 📄 function_registry.py  # AI function calling registry
│   │   │   ├── 📄 conversation.py       # Conversation management
│   │   │   ├── 📄 summarizer.py         # Document/text summarization
│   │   │   ├── 📄 code_assistant.py     # AI coding assistant
│   │   │   └── 📄 search_engine.py      # AI-powered search
│   │   └── 📁 system/
│   │       ├── 📄 __init__.py
│   │       ├── 📄 monitor.py            # CPU/RAM/GPU/Battery monitoring
│   │       ├── 📄 process_manager.py    # Background process management
│   │       └── 📄 network.py            # Network monitoring
│   │
│   ├── 📁 plugins/                      # Plugin System
│   │   ├── 📄 __init__.py
│   │   ├── 📄 base.py                   # Base plugin interface
│   │   ├── 📄 loader.py                 # Dynamic plugin loader
│   │   ├── 📄 registry.py              # Plugin registry
│   │   ├── 📁 weather/
│   │   │   ├── 📄 __init__.py
│   │   │   └── 📄 plugin.py             # Weather plugin
│   │   ├── 📁 calendar_plugin/
│   │   │   ├── 📄 __init__.py
│   │   │   └── 📄 plugin.py             # Calendar integration
│   │   ├── 📁 email_plugin/
│   │   │   ├── 📄 __init__.py
│   │   │   └── 📄 plugin.py             # Email management
│   │   ├── 📁 music/
│   │   │   ├── 📄 __init__.py
│   │   │   └── 📄 plugin.py             # Music/media control
│   │   ├── 📁 news/
│   │   │   ├── 📄 __init__.py
│   │   │   └── 📄 plugin.py             # News summarization
│   │   ├── 📁 translator/
│   │   │   ├── 📄 __init__.py
│   │   │   └── 📄 plugin.py             # Translation assistant
│   │   └── 📁 reminder/
│   │       ├── 📄 __init__.py
│   │       └── 📄 plugin.py             # Reminders & scheduling
│   │
│   ├── 📁 models/                       # Data Models
│   │   ├── 📄 __init__.py
│   │   ├── 📄 database.py               # Database engine & session
│   │   ├── 📄 base.py                   # SQLAlchemy base model
│   │   ├── 📄 user.py                   # User model
│   │   ├── 📄 conversation.py           # Conversation & message models
│   │   ├── 📄 memory.py                 # AI memory model
│   │   ├── 📄 plugin_data.py            # Plugin state model
│   │   └── 📄 system_log.py             # System log model
│   │
│   ├── 📁 schemas/                      # Pydantic Schemas
│   │   ├── 📄 __init__.py
│   │   ├── 📄 chat.py                   # Chat request/response schemas
│   │   ├── 📄 voice.py                  # Voice schemas
│   │   ├── 📄 vision.py                 # Vision schemas
│   │   ├── 📄 system.py                 # System monitoring schemas
│   │   └── 📄 websocket.py              # WebSocket message schemas
│   │
│   └── 📁 utils/                        # Utilities
│       ├── 📄 __init__.py
│       ├── 📄 crypto.py                 # Encryption utilities
│       ├── 📄 validators.py             # Input validation
│       ├── 📄 decorators.py             # Common decorators
│       ├── 📄 exceptions.py             # Custom exceptions
│       └── 📄 helpers.py                # General helpers
│
├── 📁 ui/                              # PyQt6 Frontend
│   ├── 📄 __init__.py
│   ├── 📄 app.py                        # QApplication setup
│   ├── 📄 main_window.py               # Main window (frameless, holographic)
│   ├── 📁 styles/
│   │   ├── 📄 theme.py                  # Theme engine (colors, fonts, effects)
│   │   ├── 📄 jarvis_dark.qss           # Main QSS stylesheet
│   │   └── 📄 animations.py             # Animation presets
│   ├── 📁 widgets/
│   │   ├── 📄 __init__.py
│   │   ├── 📄 glass_card.py             # Glassmorphism card widget
│   │   ├── 📄 audio_visualizer.py       # Circular audio waveform
│   │   ├── 📄 ai_waveform.py            # AI speaking waveform
│   │   ├── 📄 neon_button.py            # Neon-glow buttons
│   │   ├── 📄 holo_text.py             # Holographic text display
│   │   ├── 📄 system_monitor.py         # System stats widget
│   │   ├── 📄 chat_bubble.py            # Chat message bubbles
│   │   ├── 📄 sidebar.py               # Navigation sidebar
│   │   ├── 📄 status_indicator.py       # AI status display
│   │   ├── 📄 floating_overlay.py       # Floating assistant overlay
│   │   └── 📄 particle_background.py    # Animated particle background
│   ├── 📁 pages/
│   │   ├── 📄 __init__.py
│   │   ├── 📄 home.py                   # Home/dashboard page
│   │   ├── 📄 chat.py                   # Chat interface page
│   │   ├── 📄 vision.py                 # Vision AI page
│   │   ├── 📄 automation.py             # Automation control page
│   │   ├── 📄 system.py                 # System monitor page
│   │   ├── 📄 plugins.py               # Plugin manager page
│   │   └── 📄 settings.py              # Settings page
│   └── 📁 assets/
│       ├── 📁 icons/                    # SVG icons
│       ├── 📁 fonts/                    # Custom fonts (Orbitron, Rajdhani)
│       └── 📁 sounds/                   # UI sound effects
│
├── 📁 migrations/                       # Alembic database migrations
│   ├── 📄 env.py
│   ├── 📄 script.py.mako
│   └── 📁 versions/
│
├── 📁 tests/                           # Test suite
│   ├── 📄 __init__.py
│   ├── 📄 conftest.py                   # Pytest fixtures
│   ├── 📁 unit/
│   │   ├── 📄 test_orchestrator.py
│   │   ├── 📄 test_gemini_client.py
│   │   ├── 📄 test_voice_pipeline.py
│   │   ├── 📄 test_plugins.py
│   │   └── 📄 test_automation.py
│   ├── 📁 integration/
│   │   ├── 📄 test_api.py
│   │   ├── 📄 test_websocket.py
│   │   └── 📄 test_full_pipeline.py
│   └── 📁 e2e/
│       └── 📄 test_ui.py
│
├── 📁 scripts/                          # Utility scripts
│   ├── 📄 install.py                    # Cross-platform installer
│   ├── 📄 setup_db.py                   # Database initialization
│   └── 📄 download_models.py           # Download ML models
│
├── 📁 docs/                            # Documentation
│   ├── 📄 api.md                        # API documentation
│   ├── 📄 plugins.md                    # Plugin development guide
│   ├── 📄 architecture.md              # Architecture deep-dive
│   └── 📄 deployment.md                # Deployment guide
│
└── 📁 .github/
    └── 📁 workflows/
        ├── 📄 ci.yml                    # CI pipeline
        └── 📄 release.yml              # Release pipeline
```

---

## Database Schema

```mermaid
erDiagram
    users {
        int id PK
        string username UK
        string email UK
        string password_hash
        blob face_encoding
        blob voice_print
        json preferences
        datetime created_at
        datetime updated_at
    }

    conversations {
        int id PK
        int user_id FK
        string title
        string status
        json metadata
        datetime created_at
        datetime updated_at
    }

    messages {
        int id PK
        int conversation_id FK
        string role
        text content
        json tool_calls
        json tool_results
        json metadata
        float tokens_used
        datetime created_at
    }

    memories {
        int id PK
        int user_id FK
        string memory_type
        text content
        text embedding
        float importance
        int access_count
        datetime last_accessed
        datetime created_at
    }

    plugin_states {
        int id PK
        string plugin_name UK
        boolean is_active
        json config
        json state
        datetime last_run
        datetime created_at
    }

    automation_scripts {
        int id PK
        int user_id FK
        string name
        text script_content
        string trigger_type
        string trigger_value
        boolean is_active
        datetime created_at
    }

    system_logs {
        int id PK
        string level
        string source
        text message
        json extra
        datetime created_at
    }

    reminders {
        int id PK
        int user_id FK
        text content
        datetime remind_at
        string recurrence
        boolean is_completed
        datetime created_at
    }

    users ||--o{ conversations : has
    conversations ||--o{ messages : contains
    users ||--o{ memories : has
    users ||--o{ automation_scripts : creates
    users ||--o{ reminders : has
```

---

## Phased Development Plan

### Phase 1: Core Foundation (Building Now)
> **Goal**: Fully functional voice-controlled AI assistant with cinematic UI

| Component | Features |
|---|---|
| **Backend** | FastAPI server, WebSocket communication, async architecture |
| **AI Core** | Gemini integration, AI orchestrator, function calling, conversation management |
| **Voice** | Wake word detection, Whisper STT, edge-tts, voice activity detection |
| **UI** | Holographic main window, glassmorphism cards, audio visualizer, chat interface, sidebar navigation, particle background, neon theme |
| **Automation** | App launcher, OS control (volume/brightness), voice-controlled terminal |
| **Data** | SQLite database, conversation history, AI memory |
| **Infra** | Config system, logging, Docker setup, requirements, README |

#### Phase 1 — Files to Create

##### Infrastructure & Config
- [NEW] `pyproject.toml` — Project metadata, build config
- [NEW] `requirements.txt` — Production dependencies
- [NEW] `requirements-dev.txt` — Dev/test dependencies
- [NEW] `.env.example` — Environment template
- [NEW] `.gitignore` — Git ignore rules
- [NEW] `Makefile` — Dev commands
- [NEW] `README.md` — Project documentation
- [NEW] `Dockerfile` — Container image
- [NEW] `docker-compose.yml` — Multi-service setup
- [NEW] `config/__init__.py`
- [NEW] `config/settings.py` — Pydantic Settings
- [NEW] `config/constants.py` — App constants
- [NEW] `config/logging_config.py` — Structured logging

##### Backend Core
- [NEW] `jarvis/__init__.py`
- [NEW] `jarvis/app.py` — FastAPI application factory
- [NEW] `jarvis/main.py` — Entry point
- [NEW] `jarvis/api/__init__.py`
- [NEW] `jarvis/api/dependencies.py`
- [NEW] `jarvis/api/routes/__init__.py`
- [NEW] `jarvis/api/routes/chat.py`
- [NEW] `jarvis/api/routes/voice.py`
- [NEW] `jarvis/api/routes/system.py`
- [NEW] `jarvis/api/routes/auth.py`
- [NEW] `jarvis/api/websocket/__init__.py`
- [NEW] `jarvis/api/websocket/manager.py`
- [NEW] `jarvis/api/websocket/handlers.py`
- [NEW] `jarvis/api/websocket/events.py`
- [NEW] `jarvis/api/middleware/__init__.py`
- [NEW] `jarvis/api/middleware/auth.py`
- [NEW] `jarvis/api/middleware/cors.py`

##### AI Orchestration
- [NEW] `jarvis/core/__init__.py`
- [NEW] `jarvis/core/orchestrator.py`
- [NEW] `jarvis/core/intent_router.py`
- [NEW] `jarvis/core/context_manager.py`
- [NEW] `jarvis/core/memory.py`
- [NEW] `jarvis/core/personality.py`
- [NEW] `jarvis/core/pipeline.py`

##### Services
- [NEW] `jarvis/services/__init__.py`
- [NEW] `jarvis/services/voice/__init__.py`
- [NEW] `jarvis/services/voice/wake_word.py`
- [NEW] `jarvis/services/voice/speech_to_text.py`
- [NEW] `jarvis/services/voice/text_to_speech.py`
- [NEW] `jarvis/services/voice/voice_activity.py`
- [NEW] `jarvis/services/voice/audio_utils.py`
- [NEW] `jarvis/services/ai/__init__.py`
- [NEW] `jarvis/services/ai/gemini_client.py`
- [NEW] `jarvis/services/ai/function_registry.py`
- [NEW] `jarvis/services/ai/conversation.py`
- [NEW] `jarvis/services/automation/__init__.py`
- [NEW] `jarvis/services/automation/app_launcher.py`
- [NEW] `jarvis/services/automation/os_control.py`
- [NEW] `jarvis/services/system/__init__.py`
- [NEW] `jarvis/services/system/monitor.py`

##### Data Layer
- [NEW] `jarvis/models/__init__.py`
- [NEW] `jarvis/models/database.py`
- [NEW] `jarvis/models/base.py`
- [NEW] `jarvis/models/user.py`
- [NEW] `jarvis/models/conversation.py`
- [NEW] `jarvis/models/memory.py`
- [NEW] `jarvis/schemas/__init__.py`
- [NEW] `jarvis/schemas/chat.py`
- [NEW] `jarvis/schemas/voice.py`
- [NEW] `jarvis/schemas/system.py`
- [NEW] `jarvis/schemas/websocket.py`

##### Utilities
- [NEW] `jarvis/utils/__init__.py`
- [NEW] `jarvis/utils/crypto.py`
- [NEW] `jarvis/utils/exceptions.py`
- [NEW] `jarvis/utils/helpers.py`

##### Plugin System
- [NEW] `jarvis/plugins/__init__.py`
- [NEW] `jarvis/plugins/base.py`
- [NEW] `jarvis/plugins/loader.py`
- [NEW] `jarvis/plugins/registry.py`
- [NEW] `jarvis/plugins/weather/__init__.py`
- [NEW] `jarvis/plugins/weather/plugin.py`

##### Frontend (PyQt6)
- [NEW] `ui/__init__.py`
- [NEW] `ui/app.py`
- [NEW] `ui/main_window.py`
- [NEW] `ui/styles/theme.py`
- [NEW] `ui/styles/jarvis_dark.qss`
- [NEW] `ui/styles/animations.py`
- [NEW] `ui/widgets/__init__.py`
- [NEW] `ui/widgets/glass_card.py`
- [NEW] `ui/widgets/audio_visualizer.py`
- [NEW] `ui/widgets/ai_waveform.py`
- [NEW] `ui/widgets/neon_button.py`
- [NEW] `ui/widgets/holo_text.py`
- [NEW] `ui/widgets/system_monitor.py`
- [NEW] `ui/widgets/chat_bubble.py`
- [NEW] `ui/widgets/sidebar.py`
- [NEW] `ui/widgets/status_indicator.py`
- [NEW] `ui/widgets/floating_overlay.py`
- [NEW] `ui/widgets/particle_background.py`
- [NEW] `ui/pages/__init__.py`
- [NEW] `ui/pages/home.py`
- [NEW] `ui/pages/chat.py`
- [NEW] `ui/pages/system.py`
- [NEW] `ui/pages/settings.py`

##### Tests
- [NEW] `tests/__init__.py`
- [NEW] `tests/conftest.py`
- [NEW] `tests/unit/test_orchestrator.py`
- [NEW] `tests/unit/test_gemini_client.py`

##### CI/CD
- [NEW] `.github/workflows/ci.yml`

---

### Phase 2: Desktop Automation & Productivity (Future)
- File search & management, AI file organizer
- Browser automation (Playwright)
- Clipboard manager AI
- Smart reminders & scheduling
- Voice-controlled terminal (enhanced)
- Smart download manager
- Custom AI command creation
- AI-powered coding assistant
- PDF/document summarizer

### Phase 3: Computer Vision & Security (Future)
- Face recognition login
- Emotion detection
- Gesture control
- Object detection (YOLO)
- OCR text recognition
- Screen analysis & understanding
- Camera surveillance mode
- Intruder detection
- Voice authentication
- Face authentication

### Phase 4: Communication & Scaling (Future)
- MySQL migration
- Redis caching
- Email & message management
- Calendar integration
- Meeting assistant
- Live transcription
- Translation assistant
- News summarization
- Real-time weather (enhanced)
- Multi-user support

### Phase 5: Entertainment & Advanced AI (Future)
- Music & media control
- YouTube/video control
- Smart media recommendations
- AI learning from user habits
- Personalized AI behavior
- AI-generated reports
- AI-powered search engine
- Local LLM integration
- Multi-agent AI support

### Phase 6: IoT & Enterprise (Future)
- Home automation control
- Smart device integration (Philips Hue, TP-Link, etc.)
- IoT control dashboard
- Remote PC control
- Multi-monitor management
- Advanced security hardening
- Performance profiling
- Production deployment guide

---

## API Documentation (Phase 1)

### REST Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/chat/message` | Send a text message to JARVIS |
| `GET` | `/api/v1/chat/history` | Get conversation history |
| `POST` | `/api/v1/chat/conversation` | Create new conversation |
| `DELETE` | `/api/v1/chat/conversation/{id}` | Delete conversation |
| `POST` | `/api/v1/voice/transcribe` | Transcribe audio file |
| `POST` | `/api/v1/voice/synthesize` | Generate speech from text |
| `GET` | `/api/v1/system/status` | System health & metrics |
| `GET` | `/api/v1/system/monitor` | Real-time system stats |
| `GET` | `/api/v1/plugins` | List all plugins |
| `POST` | `/api/v1/plugins/{name}/toggle` | Enable/disable plugin |
| `POST` | `/api/v1/auth/login` | User authentication |

### WebSocket Events

| Event | Direction | Description |
|---|---|---|
| `chat.message` | Client → Server | Send chat message |
| `chat.response` | Server → Client | AI response (streamed) |
| `chat.function_call` | Server → Client | AI tool execution notification |
| `voice.transcript` | Server → Client | Real-time transcription |
| `voice.status` | Server → Client | Voice pipeline status |
| `system.metrics` | Server → Client | System metrics update |
| `ai.status` | Server → Client | AI status (thinking/speaking/idle) |
| `ai.error` | Server → Client | Error notification |

---

## UI Wireframe Description

### Main Window Layout
```
┌─────────────────────────────────────────────────────────────────┐
│  ╔══ SIDEBAR ══╗  ┌──────────────── MAIN CONTENT ───────────┐  │
│  ║  🏠 Home    ║  │                                         │  │
│  ║  💬 Chat    ║  │    ┌───────── GLASS CARD ──────────┐    │  │
│  ║  👁️ Vision  ║  │    │                                │    │  │
│  ║  ⚙️ Auto    ║  │    │   CIRCULAR AUDIO VISUALIZER   │    │  │
│  ║  📊 System  ║  │    │        ╭─────────╮             │    │  │
│  ║  🔌 Plugins ║  │    │       │  JARVIS  │             │    │  │
│  ║  ⚙️ Settings║  │    │        ╰─────────╯             │    │  │
│  ║             ║  │    │   "How can I help you, sir?"   │    │  │
│  ║             ║  │    │                                │    │  │
│  ║             ║  │    └────────────────────────────────┘    │  │
│  ║             ║  │                                         │  │
│  ║  ┌────────┐ ║  │    ┌──STATS──┐ ┌──WEATHER─┐ ┌─TASKS──┐│  │
│  ║  │AI      │ ║  │    │CPU: 23% │ │ 28°C ☀️  │ │ 3 Due  ││  │
│  ║  │STATUS  │ ║  │    │RAM: 45% │ │ Mumbai   │ │ 1 Now  ││  │
│  ║  │● READY │ ║  │    │GPU: 12% │ │ Sunny    │ │        ││  │
│  ║  └────────┘ ║  │    └─────────┘ └──────────┘ └────────┘│  │
│  ╚═════════════╝  └─────────────────────────────────────────┘  │
│  ┌──────────── BOTTOM BAR ──────────────────────────────────┐  │
│  │  🎤 [Voice Input]  │  📝 Type a message...   │  [Send]  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Color Palette (Iron Man / JARVIS Theme)
```
Primary Blue:     #00D4FF (Neon Cyan)
Secondary Blue:   #0099CC
Accent Gold:      #FFB800
Accent Orange:    #FF6B00
Background Dark:  #0A0E17
Card Background:  rgba(13, 20, 35, 0.85)
Glass Border:     rgba(0, 212, 255, 0.2)
Text Primary:     #E8F4FD
Text Secondary:   #7B8FA3
Success Green:    #00FF88
Error Red:        #FF3366
Warning Amber:    #FFB800
```

---

## Verification Plan

### Automated Tests
```bash
# Run unit tests
pytest tests/unit/ -v --cov=jarvis --cov-report=html

# Run integration tests (requires running backend)
pytest tests/integration/ -v

# Type checking
mypy jarvis/ --ignore-missing-imports

# Linting
ruff check jarvis/ ui/

# Format check
ruff format --check jarvis/ ui/
```

### Manual Verification
1. **Backend**: Start FastAPI server, verify OpenAPI docs at `/docs`
2. **WebSocket**: Connect via WebSocket client, send chat message, verify streamed response
3. **Voice**: Test wake word → STT → AI response → TTS full pipeline
4. **UI**: Launch PyQt6 app, verify holographic theme renders correctly, test all navigation pages
5. **Automation**: Test "open notepad", "set volume to 50%", voice commands
6. **System Monitor**: Verify real-time CPU/RAM/Battery stats updating in UI
7. **Docker**: Build and run via `docker-compose up`, verify all services start

---

## Key Design Decisions

1. **FastAPI over Flask**: Async-first architecture, native WebSocket support, automatic OpenAPI docs, Pydantic integration
2. **PyQt6 over Electron**: Native performance, lower memory footprint, Python-native (no JS bridge), QPainter for custom holographic effects
3. **SQLite first**: Zero-config for development, portable, sufficient for single-user desktop assistant
4. **edge-tts default**: Zero API key required, good quality, free — with ElevenLabs as premium plugin
5. **Plugin architecture**: Every feature beyond core AI is a plugin, enabling hot-loading and community extensions
6. **Separate processes**: Backend (FastAPI) and Frontend (PyQt6) run as separate processes communicating via WebSocket, enabling independent scaling and testing

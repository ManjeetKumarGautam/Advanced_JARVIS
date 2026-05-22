# 🤖 J.A.R.V.I.S. — AI Desktop Assistant

> **Just A Rather Very Intelligent System**  
> A production-level, futuristic AI desktop assistant inspired by Iron Man, built with Python.

![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)
![PyQt6](https://img.shields.io/badge/PyQt6-6.7+-orange.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

---

## ✨ Features

### 🧠 AI Core
- **Gemini AI Brain** — Google Gemini API with function calling for intelligent conversations
- **Context-Aware Responses** — Maintains conversation context across interactions
- **AI Memory System** — Learns and remembers user preferences
- **Plugin Architecture** — Extensible system for adding new capabilities
- **JARVIS Personality** — Sophisticated, witty British butler persona

### 🎤 Voice Interaction
- **Wake Word Detection** — "Hey Jarvis" activation via Picovoice Porcupine
- **Speech-to-Text** — Local Whisper-based transcription (privacy-preserving)
- **Text-to-Speech** — Natural voice responses via edge-tts / ElevenLabs
- **Voice Activity Detection** — Intelligent speech boundary detection

### 💻 Desktop Automation
- **App Launcher** — Open any application by voice or text command
- **OS Control** — Volume, brightness, screen lock via voice
- **Screenshot Capture** — Take and analyze screenshots
- **System Monitoring** — Real-time CPU, RAM, GPU, battery metrics

### 🎨 Cinematic UI
- **Iron Man-Inspired Design** — Holographic glassmorphism dark theme
- **Animated Audio Visualizer** — Arc reactor-style circular waveform
- **Particle Background** — Floating connected particles effect
- **Neon Glow Effects** — Animated hover effects on all interactive elements
- **Real-Time System Gauges** — Animated circular CPU/RAM/Battery meters

### 🔌 Plugins
- **Weather** — Real-time weather via Open-Meteo (free, no API key)
- *More plugins coming in Phase 2+*

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12 or higher
- A Google Gemini API key ([Get one here](https://ai.google.dev/))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-repo/jarvis.git
cd jarvis

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### Running JARVIS

```bash
# Start both backend + UI
python -m jarvis.main

# Or start components separately:
python -m jarvis.main --backend  # Backend only (FastAPI)
python -m jarvis.main --ui       # UI only (PyQt6)
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose up --build
```

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────┐
│                  PRESENTATION (PyQt6)                    │
│  Holographic UI │ Audio Visualizer │ Particle Background │
├──────────────────────────────────────────────────────────┤
│               COMMUNICATION (WebSocket)                  │
├──────────────────────────────────────────────────────────┤
│                API GATEWAY (FastAPI)                      │
├──────────────────────────────────────────────────────────┤
│              AI ORCHESTRATOR (Core Brain)                 │
│  Gemini │ Function Calling │ Context │ Memory │ Plugins  │
├──────────────────────────────────────────────────────────┤
│                    SERVICES                              │
│  Voice │ Automation │ System Monitor │ AI Services       │
├──────────────────────────────────────────────────────────┤
│                  DATA (SQLAlchemy)                        │
│  SQLite │ Conversations │ Memories │ Plugin State        │
└──────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
JARVIS/
├── config/          # Settings, constants, logging
├── jarvis/          # Backend application
│   ├── api/         # FastAPI routes + WebSocket
│   ├── core/        # AI orchestrator, context, memory
│   ├── services/    # Voice, AI, automation, system
│   ├── plugins/     # Plugin system + plugins
│   ├── models/      # SQLAlchemy database models
│   ├── schemas/     # Pydantic validation schemas
│   └── utils/       # Helpers, crypto, exceptions
├── ui/              # PyQt6 frontend
│   ├── styles/      # Theme, QSS stylesheet
│   ├── widgets/     # Custom widgets (glass card, visualizer, etc.)
│   └── pages/       # Home, Chat, System, Settings pages
├── tests/           # Pytest test suite
├── .github/         # CI/CD workflows
├── Dockerfile       # Container image
└── docker-compose.yml
```

---

## ⚙️ Configuration

All settings are configured via environment variables (`.env` file):

| Variable | Description | Default |
|---|---|---|
| `GOOGLE_API_KEY` | Google Gemini API key | *required* |
| `GEMINI_MODEL` | Gemini model name | `gemini-2.5-flash` |
| `WHISPER_MODEL` | Whisper STT model size | `base` |
| `TTS_ENGINE` | TTS backend | `edge-tts` |
| `TTS_VOICE` | TTS voice name | `en-US-GuyNeural` |
| `PORCUPINE_ACCESS_KEY` | Picovoice key for wake word | *optional* |
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./jarvis.db` |

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=jarvis --cov-report=html

# Run linter
ruff check jarvis/ ui/ config/
```

---

## 📋 API Documentation

When running in development mode, visit:
- **Swagger UI**: http://127.0.0.1:8741/docs
- **ReDoc**: http://127.0.0.1:8741/redoc
- **Health Check**: http://127.0.0.1:8741/health

---

## 🗺️ Roadmap

- [x] **Phase 1**: Core AI + Voice + Cinematic UI + Basic Automation
- [ ] **Phase 2**: Desktop Automation & Productivity
- [ ] **Phase 3**: Computer Vision & Security
- [ ] **Phase 4**: Communication & Scaling (MySQL, Redis)
- [ ] **Phase 5**: Entertainment & Advanced AI
- [ ] **Phase 6**: IoT & Enterprise

---

## 📄 License

This project is licensed under the MIT License.

---

<p align="center">
  <em>"Good evening, sir. All systems are online and ready."</em><br>
  <strong>— J.A.R.V.I.S.</strong>
</p>

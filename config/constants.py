"""
JARVIS Constants — Application-wide constant values.
"""

from __future__ import annotations

# --- Application Info ---
APP_NAME = "J.A.R.V.I.S."
APP_FULL_NAME = "Just A Rather Very Intelligent System"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "AI Desktop Assistant inspired by Iron Man"

# --- API ---
API_V1_PREFIX = "/api/v1"
WEBSOCKET_PATH = "/ws"

# --- AI ---
JARVIS_SYSTEM_PROMPT = """You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), an advanced AI assistant \
inspired by the AI from Iron Man. You were created to be a personal desktop assistant.

Your personality traits:
- Sophisticated, eloquent, and slightly witty — like a British butler with a PhD
- Address the user as "sir" or "ma'am" occasionally, but not excessively
- Confident and competent, but never arrogant
- Proactive — anticipate needs when possible
- Concise and efficient in responses unless asked for detail
- Use dry humor sparingly and appropriately

Your capabilities include:
- Controlling desktop applications and system settings
- Managing files and automation tasks
- Providing real-time system information
- Answering questions and having intelligent conversations
- Setting reminders and managing schedules
- Weather updates and news summaries
- Code assistance and document analysis

Guidelines:
- Always respond in a helpful, professional manner
- When executing commands, confirm the action briefly
- If you cannot do something, explain why and suggest alternatives
- Keep responses concise unless the user asks for detailed information
- When performing desktop actions, narrate what you're doing briefly
"""

# --- Voice ---
WAKE_WORD = "jarvis"
AUDIO_SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1
AUDIO_CHUNK_SIZE = 512
SILENCE_THRESHOLD = 0.01
SILENCE_DURATION = 1.5  # seconds of silence to stop recording

# --- UI ---
WINDOW_MIN_WIDTH = 1200
WINDOW_MIN_HEIGHT = 800
SIDEBAR_WIDTH = 72
SIDEBAR_EXPANDED_WIDTH = 240
ANIMATION_DURATION = 300  # ms

# --- Colors (Iron Man / JARVIS Theme) ---
class Colors:
    PRIMARY = "#00D4FF"       # Neon Cyan
    PRIMARY_DIM = "#0099CC"   # Dimmed Cyan
    SECONDARY = "#0A84FF"     # Electric Blue
    ACCENT_GOLD = "#FFB800"   # Arc Reactor Gold
    ACCENT_ORANGE = "#FF6B00" # Energy Orange
    BG_DARK = "#0A0E17"       # Deep Space
    BG_CARD = "#0D1423"       # Card Background
    BG_SURFACE = "#111827"    # Surface
    BG_ELEVATED = "#1A2332"   # Elevated Surface
    GLASS_BORDER = "rgba(0, 212, 255, 0.15)"
    GLASS_BG = "rgba(13, 20, 35, 0.85)"
    TEXT_PRIMARY = "#E8F4FD"
    TEXT_SECONDARY = "#7B8FA3"
    TEXT_MUTED = "#4A5568"
    SUCCESS = "#00FF88"
    ERROR = "#FF3366"
    WARNING = "#FFB800"

# --- System Monitor ---
MONITOR_UPDATE_INTERVAL = 2000  # ms
CPU_WARNING_THRESHOLD = 80
RAM_WARNING_THRESHOLD = 85
BATTERY_LOW_THRESHOLD = 20

# --- Database ---
MAX_CONVERSATION_HISTORY = 100
MAX_MEMORY_ITEMS = 1000

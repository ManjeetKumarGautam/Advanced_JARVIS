"""
JARVIS Personality — Defines the AI's persona, speaking style, and behavior.
"""

from __future__ import annotations

import random
from datetime import datetime

from config.constants import JARVIS_SYSTEM_PROMPT


class Personality:
    """JARVIS personality engine — controls speaking style and responses."""

    # Greetings based on time of day
    GREETINGS = {
        "morning": [
            "Good morning, sir. I trust you slept well.",
            "Good morning. All systems are online and ready.",
            "Morning, sir. Shall we review today's agenda?",
        ],
        "afternoon": [
            "Good afternoon, sir. How may I assist you?",
            "Good afternoon. All systems nominal.",
            "Afternoon, sir. Ready for your instructions.",
        ],
        "evening": [
            "Good evening, sir. How may I be of service?",
            "Good evening. All systems operational.",
            "Evening, sir. What can I do for you?",
        ],
        "night": [
            "Working late, sir? I'm here to assist.",
            "Good evening. I'll keep the lights on, metaphorically speaking.",
            "Burning the midnight oil, sir? I'm at your service.",
        ],
    }

    # Status acknowledgments
    ACKNOWLEDGMENTS = [
        "Right away, sir.",
        "On it.",
        "Consider it done.",
        "As you wish.",
        "Understood.",
        "Processing now.",
        "Working on it.",
    ]

    # Error responses
    ERROR_RESPONSES = [
        "I apologize, sir, but I've encountered a difficulty.",
        "I'm afraid something went wrong on my end.",
        "My apologies — I ran into an issue with that request.",
        "I seem to be having trouble with that. Let me try another approach.",
    ]

    # Idle/Waiting responses
    IDLE_RESPONSES = [
        "I'm here whenever you need me, sir.",
        "Standing by for your instructions.",
        "Ready and waiting.",
        "At your service.",
    ]

    @staticmethod
    def get_system_prompt() -> str:
        """Get the JARVIS system prompt for Gemini."""
        return JARVIS_SYSTEM_PROMPT

    @classmethod
    def get_greeting(cls) -> str:
        """Get a time-appropriate greeting."""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            period = "morning"
        elif 12 <= hour < 17:
            period = "afternoon"
        elif 17 <= hour < 21:
            period = "evening"
        else:
            period = "night"

        return random.choice(cls.GREETINGS[period])

    @classmethod
    def get_acknowledgment(cls) -> str:
        """Get a random acknowledgment response."""
        return random.choice(cls.ACKNOWLEDGMENTS)

    @classmethod
    def get_error_response(cls) -> str:
        """Get a random error response."""
        return random.choice(cls.ERROR_RESPONSES)

    @classmethod
    def get_idle_response(cls) -> str:
        """Get a random idle response."""
        return random.choice(cls.IDLE_RESPONSES)

    @staticmethod
    def format_status_report(metrics: dict) -> str:
        """Format a system status report in JARVIS style."""
        return (
            f"System diagnostic complete, sir. "
            f"CPU utilization at {metrics.get('cpu_percent', 'N/A')}%, "
            f"memory at {metrics.get('ram_percent', 'N/A')}%, "
            f"with {metrics.get('disk_free_gb', 'N/A')} gigabytes of storage remaining. "
            f"Battery at {metrics.get('battery_percent', 'N/A')}%. "
            f"All systems are within normal parameters."
        )

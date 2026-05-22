"""
JARVIS Custom Exceptions.
"""

from __future__ import annotations


class JarvisError(Exception):
    """Base exception for all JARVIS errors."""

    def __init__(self, message: str = "An unexpected error occurred", code: str = "UNKNOWN"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AIError(JarvisError):
    """Error related to AI/LLM operations."""

    def __init__(self, message: str = "AI processing failed"):
        super().__init__(message, code="AI_ERROR")


class VoiceError(JarvisError):
    """Error related to voice processing."""

    def __init__(self, message: str = "Voice processing failed"):
        super().__init__(message, code="VOICE_ERROR")


class VisionError(JarvisError):
    """Error related to computer vision."""

    def __init__(self, message: str = "Vision processing failed"):
        super().__init__(message, code="VISION_ERROR")


class AutomationError(JarvisError):
    """Error related to desktop automation."""

    def __init__(self, message: str = "Automation task failed"):
        super().__init__(message, code="AUTOMATION_ERROR")


class AuthenticationError(JarvisError):
    """Error related to authentication."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, code="AUTH_ERROR")


class PluginError(JarvisError):
    """Error related to plugin system."""

    def __init__(self, message: str = "Plugin operation failed"):
        super().__init__(message, code="PLUGIN_ERROR")


class ConfigurationError(JarvisError):
    """Error related to configuration."""

    def __init__(self, message: str = "Configuration error"):
        super().__init__(message, code="CONFIG_ERROR")

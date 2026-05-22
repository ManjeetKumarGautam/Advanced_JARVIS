"""
JARVIS Plugin Base — Abstract base class for all plugins.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PluginMetadata:
    """Plugin metadata descriptor."""
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = ""
    category: str = "general"
    requires: list[str] = field(default_factory=list)
    config_schema: dict[str, Any] = field(default_factory=dict)


class BasePlugin(ABC):
    """Abstract base class for JARVIS plugins.

    All plugins must inherit from this class and implement
    the required methods.
    """

    def __init__(self) -> None:
        self._is_active: bool = False
        self._config: dict[str, Any] = {}

    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        """Return plugin metadata."""
        ...

    @property
    def is_active(self) -> bool:
        return self._is_active

    @abstractmethod
    async def activate(self) -> None:
        """Called when the plugin is activated.

        Register functions, set up resources, etc.
        """
        ...

    @abstractmethod
    async def deactivate(self) -> None:
        """Called when the plugin is deactivated.

        Clean up resources, unregister functions, etc.
        """
        ...

    async def configure(self, config: dict[str, Any]) -> None:
        """Update plugin configuration."""
        self._config = config

    def get_config(self) -> dict[str, Any]:
        """Get current plugin configuration."""
        return self._config.copy()

    async def health_check(self) -> dict[str, Any]:
        """Check plugin health status."""
        return {
            "name": self.metadata.name,
            "version": self.metadata.version,
            "is_active": self._is_active,
            "status": "healthy",
        }

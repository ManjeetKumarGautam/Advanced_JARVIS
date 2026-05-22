"""
JARVIS Plugin Registry — Manages plugin lifecycle.
"""

from __future__ import annotations

from typing import Any

from loguru import logger

from jarvis.plugins.base import BasePlugin


class PluginRegistry:
    """Registry for managing JARVIS plugins."""

    def __init__(self) -> None:
        self._plugins: dict[str, BasePlugin] = {}

    def register(self, plugin: BasePlugin) -> None:
        """Register a plugin."""
        name = plugin.metadata.name
        self._plugins[name] = plugin
        logger.info("Plugin registered: {} v{}", name, plugin.metadata.version)

    async def activate(self, name: str) -> bool:
        """Activate a plugin by name."""
        plugin = self._plugins.get(name)
        if not plugin:
            logger.warning("Plugin not found: {}", name)
            return False

        try:
            await plugin.activate()
            plugin._is_active = True
            logger.info("Plugin activated: {}", name)
            return True
        except Exception as e:
            logger.error("Failed to activate plugin {}: {}", name, str(e))
            return False

    async def deactivate(self, name: str) -> bool:
        """Deactivate a plugin by name."""
        plugin = self._plugins.get(name)
        if not plugin:
            return False

        try:
            await plugin.deactivate()
            plugin._is_active = False
            logger.info("Plugin deactivated: {}", name)
            return True
        except Exception as e:
            logger.error("Failed to deactivate plugin {}: {}", name, str(e))
            return False

    async def activate_all(self) -> None:
        """Activate all registered plugins."""
        for name in self._plugins:
            await self.activate(name)

    async def deactivate_all(self) -> None:
        """Deactivate all active plugins."""
        for name, plugin in self._plugins.items():
            if plugin.is_active:
                await self.deactivate(name)

    def get(self, name: str) -> BasePlugin | None:
        """Get a plugin by name."""
        return self._plugins.get(name)

    def list_plugins(self) -> list[dict[str, Any]]:
        """List all registered plugins."""
        return [
            {
                "name": p.metadata.name,
                "version": p.metadata.version,
                "description": p.metadata.description,
                "category": p.metadata.category,
                "is_active": p.is_active,
            }
            for p in self._plugins.values()
        ]


# Global plugin registry
plugin_registry = PluginRegistry()

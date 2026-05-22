"""
JARVIS Plugin Loader — Dynamically discovers and loads plugins.
"""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path

from loguru import logger

from jarvis.plugins.base import BasePlugin
from jarvis.plugins.registry import plugin_registry


def discover_plugins(plugins_package: str = "jarvis.plugins") -> list[BasePlugin]:
    """Discover and load all plugins in the plugins directory.

    Args:
        plugins_package: Python package path to scan for plugins.

    Returns:
        List of discovered plugin instances.
    """
    discovered: list[BasePlugin] = []

    try:
        package = importlib.import_module(plugins_package)
        package_path = Path(package.__file__).parent

        for importer, module_name, is_pkg in pkgutil.iter_modules([str(package_path)]):
            if not is_pkg:
                continue  # Only scan sub-packages

            if module_name.startswith("_"):
                continue  # Skip private packages

            try:
                plugin_module = importlib.import_module(
                    f"{plugins_package}.{module_name}.plugin"
                )

                # Look for a class that inherits from BasePlugin
                for attr_name in dir(plugin_module):
                    attr = getattr(plugin_module, attr_name)
                    if (
                        isinstance(attr, type)
                        and issubclass(attr, BasePlugin)
                        and attr is not BasePlugin
                    ):
                        plugin_instance = attr()
                        plugin_registry.register(plugin_instance)
                        discovered.append(plugin_instance)
                        logger.info(
                            "Discovered plugin: {} v{} ({})",
                            plugin_instance.metadata.name,
                            plugin_instance.metadata.version,
                            module_name,
                        )
                        break

            except (ImportError, AttributeError) as e:
                logger.warning("Failed to load plugin '{}': {}", module_name, str(e))
            except Exception as e:
                logger.error("Error loading plugin '{}': {}", module_name, str(e))

    except Exception as e:
        logger.error("Plugin discovery failed: {}", str(e))

    logger.info("Discovered {} plugins", len(discovered))
    return discovered


async def load_and_activate_plugins() -> None:
    """Discover all plugins and activate them."""
    discover_plugins()
    await plugin_registry.activate_all()

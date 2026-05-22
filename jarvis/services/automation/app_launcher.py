"""
JARVIS App Launcher — Opens applications by name using voice commands.

Cross-platform application launcher supporting Windows, macOS, and Linux.
"""

from __future__ import annotations

import asyncio
import os
import platform
import subprocess
import shutil
from pathlib import Path

from loguru import logger

from jarvis.utils.helpers import get_platform, run_in_thread
from jarvis.services.ai.function_registry import function_registry


# Common application mappings per platform
APP_ALIASES: dict[str, dict[str, list[str]]] = {
    "windows": {
        "notepad": ["notepad.exe"],
        "calculator": ["calc.exe"],
        "file explorer": ["explorer.exe"],
        "explorer": ["explorer.exe"],
        "paint": ["mspaint.exe"],
        "task manager": ["taskmgr.exe"],
        "command prompt": ["cmd.exe"],
        "terminal": ["wt.exe", "cmd.exe"],
        "powershell": ["powershell.exe"],
        "settings": ["ms-settings:"],
        "control panel": ["control.exe"],
        "snipping tool": ["snippingtool.exe"],
        "browser": ["start", "msedge"],
        "chrome": ["chrome.exe"],
        "edge": ["msedge.exe"],
        "firefox": ["firefox.exe"],
        "word": ["winword.exe"],
        "excel": ["excel.exe"],
        "powerpoint": ["powerpnt.exe"],
        "outlook": ["outlook.exe"],
        "vscode": ["code"],
        "visual studio code": ["code"],
        "spotify": ["spotify.exe"],
        "discord": ["discord.exe"],
        "slack": ["slack.exe"],
    },
    "macos": {
        "finder": ["open", "-a", "Finder"],
        "safari": ["open", "-a", "Safari"],
        "chrome": ["open", "-a", "Google Chrome"],
        "terminal": ["open", "-a", "Terminal"],
        "calculator": ["open", "-a", "Calculator"],
        "settings": ["open", "-a", "System Preferences"],
        "vscode": ["open", "-a", "Visual Studio Code"],
        "spotify": ["open", "-a", "Spotify"],
        "notes": ["open", "-a", "Notes"],
        "mail": ["open", "-a", "Mail"],
    },
    "linux": {
        "terminal": ["x-terminal-emulator"],
        "file manager": ["nautilus", "thunar", "dolphin"],
        "calculator": ["gnome-calculator", "kcalc"],
        "browser": ["xdg-open", "https://"],
        "firefox": ["firefox"],
        "chrome": ["google-chrome"],
        "vscode": ["code"],
        "settings": ["gnome-control-center"],
        "text editor": ["gedit", "kate", "nano"],
    },
}


class AppLauncher:
    """Cross-platform application launcher."""

    def __init__(self) -> None:
        self._platform = get_platform()
        self._aliases = APP_ALIASES.get(self._platform, {})
        self._register_functions()

    def _register_functions(self) -> None:
        """Register app launcher functions for AI tool calling."""

        @function_registry.register(
            name="open_application",
            description="Open a desktop application by name. Examples: 'notepad', 'calculator', 'chrome', 'terminal', 'vscode', 'spotify'",
            parameters={
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "Name of the application to open (e.g., 'chrome', 'notepad', 'calculator')",
                    }
                },
                "required": ["app_name"],
            },
            category="automation",
        )
        async def open_application(app_name: str) -> dict:
            return await self.open(app_name)

        @function_registry.register(
            name="close_application",
            description="Close/kill a running application by name",
            parameters={
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "Name of the application to close",
                    }
                },
                "required": ["app_name"],
            },
            category="automation",
        )
        async def close_application(app_name: str) -> dict:
            return await self.close(app_name)

    async def open(self, app_name: str) -> dict:
        """Open an application by name.

        Args:
            app_name: Application name (e.g., "chrome", "notepad").

        Returns:
            Dict with status and message.
        """
        app_name_lower = app_name.lower().strip()
        logger.info("Opening application: {}", app_name)

        # Check aliases first
        if app_name_lower in self._aliases:
            commands = self._aliases[app_name_lower]
            return await self._launch(commands, app_name)

        # Try direct execution
        return await self._launch_direct(app_name)

    async def _launch(self, commands: list[str], app_name: str) -> dict:
        """Launch an application from a command list."""
        try:
            if self._platform == "windows":
                # Try each command until one works
                for cmd in commands:
                    if cmd.startswith("ms-"):
                        # Windows URI scheme
                        await run_in_thread(os.startfile, cmd)
                        return {"status": "success", "message": f"Opened {app_name}"}
                    
                    exe_path = shutil.which(cmd)
                    if exe_path:
                        await run_in_thread(
                            subprocess.Popen,
                            [exe_path],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                        )
                        return {"status": "success", "message": f"Opened {app_name}"}

                # If no which match, try direct
                await run_in_thread(
                    subprocess.Popen,
                    commands,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return {"status": "success", "message": f"Opened {app_name}"}

            else:
                await run_in_thread(
                    subprocess.Popen,
                    commands,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return {"status": "success", "message": f"Opened {app_name}"}

        except FileNotFoundError:
            return {"status": "error", "message": f"Application '{app_name}' not found"}
        except Exception as e:
            logger.error("Failed to open {}: {}", app_name, str(e))
            return {"status": "error", "message": f"Failed to open {app_name}: {str(e)}"}

    async def _launch_direct(self, app_name: str) -> dict:
        """Try to launch an application by direct name."""
        try:
            if self._platform == "windows":
                await run_in_thread(
                    subprocess.Popen,
                    f'start "" "{app_name}"',
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            elif self._platform == "macos":
                await run_in_thread(
                    subprocess.Popen,
                    ["open", "-a", app_name],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                await run_in_thread(
                    subprocess.Popen,
                    [app_name],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            return {"status": "success", "message": f"Opened {app_name}"}
        except Exception as e:
            return {"status": "error", "message": f"Application '{app_name}' not found: {str(e)}"}

    async def close(self, app_name: str) -> dict:
        """Close a running application."""
        try:
            if self._platform == "windows":
                result = await run_in_thread(
                    subprocess.run,
                    ["taskkill", "/IM", f"{app_name}*", "/F"],
                    capture_output=True,
                    text=True,
                )
            else:
                result = await run_in_thread(
                    subprocess.run,
                    ["pkill", "-f", app_name],
                    capture_output=True,
                    text=True,
                )

            if result.returncode == 0:
                return {"status": "success", "message": f"Closed {app_name}"}
            else:
                return {"status": "error", "message": f"Could not close {app_name}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

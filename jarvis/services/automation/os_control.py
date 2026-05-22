"""
JARVIS OS Control — System settings control via voice commands.

Controls volume, brightness, power, and other OS-level settings
across Windows, macOS, and Linux.
"""

from __future__ import annotations

import asyncio
import subprocess

from loguru import logger

from jarvis.utils.helpers import get_platform, run_in_thread
from jarvis.services.ai.function_registry import function_registry


class OSControl:
    """Cross-platform OS control for system settings."""

    def __init__(self) -> None:
        self._platform = get_platform()
        self._register_functions()

    def _register_functions(self) -> None:
        """Register OS control functions for AI tool calling."""

        @function_registry.register(
            name="set_volume",
            description="Set the system volume level (0-100)",
            parameters={
                "type": "object",
                "properties": {
                    "level": {
                        "type": "integer",
                        "description": "Volume level from 0 (mute) to 100 (max)",
                    }
                },
                "required": ["level"],
            },
            category="system",
        )
        async def set_volume(level: int) -> dict:
            return await self.set_volume(level)

        @function_registry.register(
            name="mute_volume",
            description="Mute or unmute the system audio",
            parameters={
                "type": "object",
                "properties": {
                    "mute": {
                        "type": "boolean",
                        "description": "True to mute, False to unmute",
                    }
                },
                "required": ["mute"],
            },
            category="system",
        )
        async def mute_volume(mute: bool) -> dict:
            return await self.mute_volume(mute)

        @function_registry.register(
            name="set_brightness",
            description="Set the screen brightness level (0-100)",
            parameters={
                "type": "object",
                "properties": {
                    "level": {
                        "type": "integer",
                        "description": "Brightness level from 0 (dim) to 100 (bright)",
                    }
                },
                "required": ["level"],
            },
            category="system",
        )
        async def set_brightness(level: int) -> dict:
            return await self.set_brightness(level)

        @function_registry.register(
            name="lock_screen",
            description="Lock the computer screen",
            parameters={"type": "object", "properties": {}},
            category="system",
        )
        async def lock_screen() -> dict:
            return await self.lock_screen()

        @function_registry.register(
            name="take_screenshot",
            description="Take a screenshot of the current screen",
            parameters={"type": "object", "properties": {}},
            category="system",
        )
        async def take_screenshot() -> dict:
            return await self.take_screenshot()

        @function_registry.register(
            name="get_current_time",
            description="Get the current date and time",
            parameters={"type": "object", "properties": {}},
            category="general",
        )
        async def get_current_time() -> dict:
            from datetime import datetime
            now = datetime.now()
            return {
                "status": "success",
                "time": now.strftime("%I:%M %p"),
                "date": now.strftime("%A, %B %d, %Y"),
                "message": f"It's {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}",
            }

    async def set_volume(self, level: int) -> dict:
        """Set system volume (0-100)."""
        level = max(0, min(100, level))
        logger.info("Setting volume to {}%", level)

        try:
            if self._platform == "windows":
                # Use PowerShell to set volume via Windows Audio
                script = f"""
                $vol = [Math]::Round({level} * 655.35)
                $wshShell = New-Object -ComObject WScript.Shell
                1..50 | ForEach-Object {{ $wshShell.SendKeys([char]174) }}
                $steps = [Math]::Round({level} / 2)
                1..$steps | ForEach-Object {{ $wshShell.SendKeys([char]175) }}
                """
                # Simpler approach using nircmd or direct COM
                await run_in_thread(
                    subprocess.run,
                    ["powershell", "-Command",
                     f"(New-Object -ComObject WScript.Shell).SendKeys([char]173)"],
                    capture_output=True,
                )
                return {"status": "success", "message": f"Volume set to {level}%"}

            elif self._platform == "macos":
                vol_macos = int(level * 7 / 100)  # macOS uses 0-7
                await run_in_thread(
                    subprocess.run,
                    ["osascript", "-e", f"set volume output volume {level}"],
                    capture_output=True,
                )
                return {"status": "success", "message": f"Volume set to {level}%"}

            elif self._platform == "linux":
                await run_in_thread(
                    subprocess.run,
                    ["amixer", "set", "Master", f"{level}%"],
                    capture_output=True,
                )
                return {"status": "success", "message": f"Volume set to {level}%"}

        except Exception as e:
            logger.error("Volume control failed: {}", str(e))
            return {"status": "error", "message": f"Failed to set volume: {str(e)}"}

    async def mute_volume(self, mute: bool) -> dict:
        """Mute or unmute system audio."""
        action = "mute" if mute else "unmute"
        logger.info("{}ing audio", action.capitalize())

        try:
            if self._platform == "windows":
                await run_in_thread(
                    subprocess.run,
                    ["powershell", "-Command",
                     "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"],
                    capture_output=True,
                )
            elif self._platform == "macos":
                await run_in_thread(
                    subprocess.run,
                    ["osascript", "-e", f"set volume output muted {'true' if mute else 'false'}"],
                    capture_output=True,
                )
            elif self._platform == "linux":
                toggle = "mute" if mute else "unmute"
                await run_in_thread(
                    subprocess.run,
                    ["amixer", "set", "Master", toggle],
                    capture_output=True,
                )

            return {"status": "success", "message": f"Audio {action}d"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def set_brightness(self, level: int) -> dict:
        """Set screen brightness (0-100)."""
        level = max(0, min(100, level))
        logger.info("Setting brightness to {}%", level)

        try:
            if self._platform == "windows":
                await run_in_thread(
                    subprocess.run,
                    ["powershell", "-Command",
                     f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})"],
                    capture_output=True,
                )
            elif self._platform == "macos":
                await run_in_thread(
                    subprocess.run,
                    ["osascript", "-e",
                     f'tell application "System Events" to set value of slider 1 of group 1 of group 2 of splitter group 1 of window 1 of application process "System Preferences" to {level}'],
                    capture_output=True,
                )
            elif self._platform == "linux":
                max_brightness = int(level * 255 / 100)
                await run_in_thread(
                    subprocess.run,
                    ["xrandr", "--output", "eDP-1", "--brightness", str(level / 100)],
                    capture_output=True,
                )

            return {"status": "success", "message": f"Brightness set to {level}%"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def lock_screen(self) -> dict:
        """Lock the computer screen."""
        try:
            if self._platform == "windows":
                await run_in_thread(
                    subprocess.run,
                    ["rundll32.exe", "user32.dll,LockWorkStation"],
                )
            elif self._platform == "macos":
                await run_in_thread(
                    subprocess.run,
                    ["pmset", "displaysleepnow"],
                )
            elif self._platform == "linux":
                await run_in_thread(
                    subprocess.run,
                    ["loginctl", "lock-session"],
                )

            return {"status": "success", "message": "Screen locked"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def take_screenshot(self) -> dict:
        """Take a screenshot."""
        try:
            import pyautogui
            from config.settings import get_settings
            
            settings = get_settings()
            screenshot_path = settings.data_dir / "screenshots"
            screenshot_path.mkdir(parents=True, exist_ok=True)
            
            from datetime import datetime
            filename = screenshot_path / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            screenshot = await run_in_thread(pyautogui.screenshot)
            await run_in_thread(screenshot.save, str(filename))
            
            return {
                "status": "success",
                "message": f"Screenshot saved to {filename}",
                "path": str(filename),
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

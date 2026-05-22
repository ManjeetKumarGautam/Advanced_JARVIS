"""
JARVIS WebSocket Handlers — Process incoming WebSocket messages.
"""

from __future__ import annotations

import json
from typing import Any

from loguru import logger

from jarvis.api.websocket.manager import ws_manager
from jarvis.core.orchestrator import Orchestrator
from jarvis.schemas.websocket import AIStatus, WSEventType


class WebSocketHandler:
    """Handles incoming WebSocket messages and routes them to services."""

    def __init__(self, orchestrator: Orchestrator) -> None:
        self._orchestrator = orchestrator

    async def handle_message(self, client_id: str, raw_data: str | dict) -> None:
        """Route an incoming WebSocket message to the appropriate handler."""
        try:
            if isinstance(raw_data, str):
                data = json.loads(raw_data)
            else:
                data = raw_data

            event = data.get("event", "")
            payload = data.get("data", {})

            handler_map = {
                WSEventType.CHAT_MESSAGE.value: self._handle_chat,
                WSEventType.VOICE_START.value: self._handle_voice_start,
                WSEventType.VOICE_STOP.value: self._handle_voice_stop,
                WSEventType.SYSTEM_REQUEST.value: self._handle_system_request,
                WSEventType.COMMAND.value: self._handle_command,
            }

            handler = handler_map.get(event)
            if handler:
                await handler(client_id, payload)
            else:
                logger.warning("Unknown WebSocket event: {}", event)
                await ws_manager.send_event(
                    client_id,
                    WSEventType.AI_ERROR,
                    {"message": f"Unknown event: {event}"},
                )

        except json.JSONDecodeError:
            logger.error("Invalid JSON from client {}", client_id)
        except Exception as e:
            logger.error("WebSocket handler error: {}", str(e))
            await ws_manager.send_event(
                client_id,
                WSEventType.AI_ERROR,
                {"message": str(e)},
            )

    async def _handle_chat(self, client_id: str, data: dict) -> None:
        """Handle a chat message — stream the AI response."""
        content = data.get("content", "").strip()
        if not content:
            return

        logger.info("Chat from {}: {}", client_id, content[:100])

        # Send status: thinking
        await ws_manager.send_event(
            client_id,
            WSEventType.AI_STATUS,
            {"status": AIStatus.THINKING.value, "message": "Processing..."},
        )

        # Stream the response
        try:
            async for chunk in self._orchestrator.process_message_stream(content):
                await ws_manager.send_stream_chunk(client_id, chunk)

            # Send final marker
            await ws_manager.send_stream_chunk(client_id, "", is_final=True)

            # Status: idle
            await ws_manager.send_event(
                client_id,
                WSEventType.AI_STATUS,
                {"status": AIStatus.IDLE.value},
            )
        except Exception as e:
            await ws_manager.send_event(
                client_id,
                WSEventType.AI_ERROR,
                {"message": str(e)},
            )

    async def _handle_voice_start(self, client_id: str, data: dict) -> None:
        """Handle voice recording start."""
        await ws_manager.send_event(
            client_id,
            WSEventType.VOICE_STATUS,
            {"is_recording": True, "message": "Listening..."},
        )

    async def _handle_voice_stop(self, client_id: str, data: dict) -> None:
        """Handle voice recording stop."""
        await ws_manager.send_event(
            client_id,
            WSEventType.VOICE_STATUS,
            {"is_recording": False, "message": "Processing audio..."},
        )

    async def _handle_system_request(self, client_id: str, data: dict) -> None:
        """Handle system information request."""
        from jarvis.services.system.monitor import SystemMonitor

        monitor = SystemMonitor()
        status = monitor.get_status()

        await ws_manager.send_event(
            client_id,
            WSEventType.SYSTEM_METRICS,
            status.model_dump(),
        )

    async def _handle_command(self, client_id: str, data: dict) -> None:
        """Handle a direct command execution."""
        command = data.get("command", "")
        args = data.get("args", {})

        try:
            from jarvis.services.ai.function_registry import function_registry

            result = await function_registry.execute(command, **args)
            await ws_manager.send_event(
                client_id,
                WSEventType.CHAT_RESPONSE,
                {"content": str(result)},
            )
        except KeyError:
            await ws_manager.send_event(
                client_id,
                WSEventType.AI_ERROR,
                {"message": f"Unknown command: {command}"},
            )

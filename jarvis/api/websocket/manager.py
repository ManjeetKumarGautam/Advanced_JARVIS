"""
JARVIS WebSocket Connection Manager — Manages real-time client connections.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from fastapi import WebSocket
from loguru import logger

from jarvis.schemas.websocket import WSEventType, WSMessage


class ConnectionManager:
    """Manages WebSocket connections for real-time communication."""

    def __init__(self) -> None:
        self._connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str) -> None:
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self._connections[client_id] = websocket
        logger.info("WebSocket connected: {}", client_id)

    def disconnect(self, client_id: str) -> None:
        """Remove a disconnected client."""
        self._connections.pop(client_id, None)
        logger.info("WebSocket disconnected: {}", client_id)

    async def send_event(
        self,
        client_id: str,
        event: WSEventType,
        data: dict[str, Any] | None = None,
    ) -> None:
        """Send an event to a specific client."""
        websocket = self._connections.get(client_id)
        if not websocket:
            return

        message = WSMessage(
            event=event,
            data=data or {},
            timestamp=datetime.now(timezone.utc),
        )

        try:
            await websocket.send_json(message.model_dump(mode="json"))
        except Exception as e:
            logger.error("Failed to send to {}: {}", client_id, str(e))
            self.disconnect(client_id)

    async def broadcast(
        self, event: WSEventType, data: dict[str, Any] | None = None
    ) -> None:
        """Broadcast an event to all connected clients."""
        disconnected = []
        for client_id, websocket in self._connections.items():
            try:
                message = WSMessage(
                    event=event,
                    data=data or {},
                    timestamp=datetime.now(timezone.utc),
                )
                await websocket.send_json(message.model_dump(mode="json"))
            except Exception:
                disconnected.append(client_id)

        for client_id in disconnected:
            self.disconnect(client_id)

    async def send_stream_chunk(
        self, client_id: str, content: str, is_final: bool = False
    ) -> None:
        """Send a streaming response chunk to a client."""
        await self.send_event(
            client_id,
            WSEventType.CHAT_STREAM,
            {"content": content, "is_final": is_final},
        )

    @property
    def active_connections(self) -> int:
        return len(self._connections)

    def is_connected(self, client_id: str) -> bool:
        return client_id in self._connections


# Global connection manager singleton
ws_manager = ConnectionManager()

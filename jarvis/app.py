"""
JARVIS FastAPI Application Factory.

Creates and configures the FastAPI application with all routes,
middleware, WebSocket endpoints, and lifecycle events.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from loguru import logger

from config.constants import API_V1_PREFIX, APP_DESCRIPTION, APP_NAME, APP_VERSION, WEBSOCKET_PATH
from config.logging_config import setup_logging
from config.settings import get_settings
from jarvis.api.dependencies import get_orchestrator
from jarvis.api.middleware.cors import setup_cors
from jarvis.api.routes import chat, system
from jarvis.api.websocket.handlers import WebSocketHandler
from jarvis.api.websocket.manager import ws_manager
from jarvis.models.database import close_db, init_db
from jarvis.plugins.loader import load_and_activate_plugins
from jarvis.services.automation.app_launcher import AppLauncher
from jarvis.services.automation.os_control import OSControl
from jarvis.utils.helpers import generate_id


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Application lifecycle manager."""
    settings = get_settings()

    # --- Startup ---
    setup_logging(settings.log_level, settings.logs_dir)
    logger.info("🚀 Starting {} v{}", APP_NAME, APP_VERSION)

    # Initialize database
    await init_db()
    logger.info("✅ Database initialized")

    # Initialize services (registers their functions)
    _app_launcher = AppLauncher()
    _os_control = OSControl()

    # Load and activate plugins
    await load_and_activate_plugins()
    logger.info("✅ Plugins loaded")

    # Initialize orchestrator
    orchestrator = get_orchestrator()
    logger.info("✅ AI Orchestrator ready")
    logger.info("🌟 {} is online and ready", APP_NAME)

    yield

    # --- Shutdown ---
    logger.info("Shutting down {}...", APP_NAME)
    await close_db()
    logger.info("Goodbye, sir.")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=APP_NAME,
        description=APP_DESCRIPTION,
        version=APP_VERSION,
        lifespan=lifespan,
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
    )

    # Middleware
    setup_cors(app)

    # REST API routes
    app.include_router(chat.router, prefix=API_V1_PREFIX)
    app.include_router(system.router, prefix=API_V1_PREFIX)

    # WebSocket endpoint
    @app.websocket(WEBSOCKET_PATH)
    async def websocket_endpoint(websocket: WebSocket):
        client_id = generate_id()
        await ws_manager.connect(websocket, client_id)

        orchestrator = get_orchestrator()
        handler = WebSocketHandler(orchestrator)

        try:
            # Send initial greeting
            await ws_manager.send_event(
                client_id,
                "notification",
                {"message": orchestrator.get_greeting(), "type": "greeting"},
            )

            while True:
                data = await websocket.receive_json()
                await handler.handle_message(client_id, data)

        except WebSocketDisconnect:
            ws_manager.disconnect(client_id)
        except Exception as e:
            logger.error("WebSocket error: {}", str(e))
            ws_manager.disconnect(client_id)

    # Health check
    @app.get("/health")
    async def health():
        return {"status": "healthy", "name": APP_NAME, "version": APP_VERSION}

    return app

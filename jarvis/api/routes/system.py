"""
JARVIS System API Routes.
"""

from __future__ import annotations

from fastapi import APIRouter

from jarvis.services.system.monitor import SystemMonitor
from jarvis.schemas.system import SystemStatus
from config.constants import APP_NAME, APP_VERSION

router = APIRouter(prefix="/system", tags=["System"])
_monitor = SystemMonitor()


@router.get("/status")
async def get_status():
    """Get application health status."""
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "status": "operational",
        "websocket_path": "/ws",
    }


@router.get("/monitor", response_model=SystemStatus)
async def get_system_monitor():
    """Get real-time system metrics."""
    return _monitor.get_status()

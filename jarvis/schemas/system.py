"""
JARVIS System Schemas — System monitoring data models.
"""

from __future__ import annotations

from pydantic import BaseModel


class CpuInfo(BaseModel):
    percent: float
    count: int
    frequency_mhz: float | None = None


class MemoryInfo(BaseModel):
    total_gb: float
    used_gb: float
    percent: float


class DiskInfo(BaseModel):
    total_gb: float
    used_gb: float
    free_gb: float
    percent: float


class BatteryInfo(BaseModel):
    percent: float | None = None
    is_plugged: bool | None = None
    time_left_hours: float | None = None


class GpuInfo(BaseModel):
    name: str = "N/A"
    load_percent: float = 0.0
    memory_used_mb: float = 0.0
    memory_total_mb: float = 0.0
    temperature_c: float | None = None


class NetworkInfo(BaseModel):
    bytes_sent_mb: float = 0.0
    bytes_recv_mb: float = 0.0
    connections: int = 0


class SystemStatus(BaseModel):
    """Full system status snapshot."""
    cpu: CpuInfo
    memory: MemoryInfo
    disk: DiskInfo
    battery: BatteryInfo
    gpu: GpuInfo | None = None
    network: NetworkInfo
    uptime_hours: float = 0.0

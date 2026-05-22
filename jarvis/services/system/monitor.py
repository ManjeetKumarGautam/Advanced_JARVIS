"""
JARVIS System Monitor — Real-time system metrics collection.

Monitors CPU, RAM, GPU, battery, disk, and network usage.
"""

from __future__ import annotations

import time

import psutil
from loguru import logger

from jarvis.schemas.system import (
    BatteryInfo,
    CpuInfo,
    DiskInfo,
    GpuInfo,
    MemoryInfo,
    NetworkInfo,
    SystemStatus,
)
from jarvis.services.ai.function_registry import function_registry


class SystemMonitor:
    """Real-time system metrics collector."""

    def __init__(self) -> None:
        self._boot_time = psutil.boot_time()
        self._register_functions()

    def _register_functions(self) -> None:
        """Register system monitor functions for AI tool calling."""

        @function_registry.register(
            name="get_system_status",
            description="Get current system status including CPU, RAM, battery, disk usage, and GPU info",
            parameters={"type": "object", "properties": {}},
            category="system",
        )
        async def get_system_status() -> dict:
            status = self.get_status()
            return {
                "status": "success",
                "cpu_percent": status.cpu.percent,
                "ram_percent": status.memory.percent,
                "ram_used_gb": status.memory.used_gb,
                "ram_total_gb": status.memory.total_gb,
                "disk_percent": status.disk.percent,
                "disk_free_gb": status.disk.free_gb,
                "battery_percent": status.battery.percent,
                "battery_plugged": status.battery.is_plugged,
                "uptime_hours": status.uptime_hours,
                "message": (
                    f"CPU: {status.cpu.percent}% | "
                    f"RAM: {status.memory.percent}% ({status.memory.used_gb:.1f}/{status.memory.total_gb:.1f} GB) | "
                    f"Disk: {status.disk.percent}% ({status.disk.free_gb:.1f} GB free) | "
                    f"Battery: {status.battery.percent or 'N/A'}%"
                ),
            }

    def get_status(self) -> SystemStatus:
        """Get a complete system status snapshot."""
        return SystemStatus(
            cpu=self._get_cpu(),
            memory=self._get_memory(),
            disk=self._get_disk(),
            battery=self._get_battery(),
            gpu=self._get_gpu(),
            network=self._get_network(),
            uptime_hours=self._get_uptime(),
        )

    def _get_cpu(self) -> CpuInfo:
        """Get CPU information."""
        freq = psutil.cpu_freq()
        return CpuInfo(
            percent=psutil.cpu_percent(interval=0.1),
            count=psutil.cpu_count() or 1,
            frequency_mhz=freq.current if freq else None,
        )

    def _get_memory(self) -> MemoryInfo:
        """Get memory (RAM) information."""
        mem = psutil.virtual_memory()
        return MemoryInfo(
            total_gb=round(mem.total / (1024**3), 2),
            used_gb=round(mem.used / (1024**3), 2),
            percent=mem.percent,
        )

    def _get_disk(self) -> DiskInfo:
        """Get disk usage information."""
        try:
            disk = psutil.disk_usage("/")
        except OSError:
            disk = psutil.disk_usage("C:\\")

        return DiskInfo(
            total_gb=round(disk.total / (1024**3), 2),
            used_gb=round(disk.used / (1024**3), 2),
            free_gb=round(disk.free / (1024**3), 2),
            percent=round(disk.percent, 1),
        )

    def _get_battery(self) -> BatteryInfo:
        """Get battery information."""
        battery = psutil.sensors_battery()
        if battery is None:
            return BatteryInfo()

        time_left = None
        if battery.secsleft > 0:
            time_left = round(battery.secsleft / 3600, 2)

        return BatteryInfo(
            percent=round(battery.percent, 1),
            is_plugged=battery.power_plugged,
            time_left_hours=time_left,
        )

    def _get_gpu(self) -> GpuInfo | None:
        """Get GPU information (requires GPUtil)."""
        try:
            import GPUtil

            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]
                return GpuInfo(
                    name=gpu.name,
                    load_percent=round(gpu.load * 100, 1),
                    memory_used_mb=round(gpu.memoryUsed, 1),
                    memory_total_mb=round(gpu.memoryTotal, 1),
                    temperature_c=gpu.temperature,
                )
        except (ImportError, Exception):
            pass
        return None

    def _get_network(self) -> NetworkInfo:
        """Get network I/O information."""
        net = psutil.net_io_counters()
        connections = len(psutil.net_connections(kind="inet"))

        return NetworkInfo(
            bytes_sent_mb=round(net.bytes_sent / (1024**2), 2),
            bytes_recv_mb=round(net.bytes_recv / (1024**2), 2),
            connections=connections,
        )

    def _get_uptime(self) -> float:
        """Get system uptime in hours."""
        return round((time.time() - self._boot_time) / 3600, 2)

    def get_cpu_percent(self) -> float:
        """Quick CPU usage check."""
        return psutil.cpu_percent(interval=0.1)

    def get_memory_percent(self) -> float:
        """Quick memory usage check."""
        return psutil.virtual_memory().percent

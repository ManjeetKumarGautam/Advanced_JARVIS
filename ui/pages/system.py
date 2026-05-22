"""
JARVIS System Page — System monitoring dashboard.
"""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout
from PyQt6.QtCore import Qt, QTimer

import psutil

from ui.styles.theme import JarvisTheme
from ui.widgets.glass_card import GlassCard
from ui.widgets.system_monitor import CircularGauge


class SystemPage(QWidget):
    """System monitoring dashboard page."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update)
        self._timer.start(2000)

        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._animate)
        self._anim_timer.start(33)

        self._update()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Title
        title = QLabel("SYSTEM DIAGNOSTICS")
        title.setFont(JarvisTheme.font_body(12))
        title.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 2px;")
        layout.addWidget(title)

        # Gauges row
        gauges_row = QHBoxLayout()
        gauges_row.setSpacing(16)

        # CPU
        cpu_card = GlassCard()
        cpu_card.content_layout.addWidget(self._make_label("CPU"))
        self._cpu_gauge = CircularGauge("Usage", 120)
        cpu_card.content_layout.addWidget(self._cpu_gauge, alignment=Qt.AlignmentFlag.AlignCenter)
        self._cpu_detail = QLabel()
        self._cpu_detail.setStyleSheet("color: #7B8FA3; background: transparent; font-size: 11px;")
        self._cpu_detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cpu_card.content_layout.addWidget(self._cpu_detail)
        gauges_row.addWidget(cpu_card)

        # RAM
        ram_card = GlassCard()
        ram_card.content_layout.addWidget(self._make_label("MEMORY"))
        self._ram_gauge = CircularGauge("Usage", 120)
        ram_card.content_layout.addWidget(self._ram_gauge, alignment=Qt.AlignmentFlag.AlignCenter)
        self._ram_detail = QLabel()
        self._ram_detail.setStyleSheet("color: #7B8FA3; background: transparent; font-size: 11px;")
        self._ram_detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ram_card.content_layout.addWidget(self._ram_detail)
        gauges_row.addWidget(ram_card)

        # Disk
        disk_card = GlassCard()
        disk_card.content_layout.addWidget(self._make_label("DISK"))
        self._disk_gauge = CircularGauge("Usage", 120)
        disk_card.content_layout.addWidget(self._disk_gauge, alignment=Qt.AlignmentFlag.AlignCenter)
        self._disk_detail = QLabel()
        self._disk_detail.setStyleSheet("color: #7B8FA3; background: transparent; font-size: 11px;")
        self._disk_detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disk_card.content_layout.addWidget(self._disk_detail)
        gauges_row.addWidget(disk_card)

        # Battery
        bat_card = GlassCard()
        bat_card.content_layout.addWidget(self._make_label("BATTERY"))
        self._bat_gauge = CircularGauge("Charge", 120)
        bat_card.content_layout.addWidget(self._bat_gauge, alignment=Qt.AlignmentFlag.AlignCenter)
        self._bat_detail = QLabel()
        self._bat_detail.setStyleSheet("color: #7B8FA3; background: transparent; font-size: 11px;")
        self._bat_detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bat_card.content_layout.addWidget(self._bat_detail)
        gauges_row.addWidget(bat_card)

        layout.addLayout(gauges_row)

        # Details card
        details_card = GlassCard()
        details_card.content_layout.addWidget(self._make_label("SYSTEM INFO"))

        self._info_grid = QGridLayout()
        self._info_grid.setSpacing(8)
        self._info_labels: dict[str, QLabel] = {}

        info_items = [
            ("OS", 0, 0), ("Hostname", 0, 2),
            ("CPU Model", 1, 0), ("Cores", 1, 2),
            ("Network Sent", 2, 0), ("Network Recv", 2, 2),
            ("Uptime", 3, 0), ("Processes", 3, 2),
        ]

        for name, row, col in info_items:
            key_label = QLabel(f"{name}:")
            key_label.setStyleSheet("color: #7B8FA3; background: transparent; font-size: 11px;")
            val_label = QLabel("--")
            val_label.setStyleSheet("color: #E8F4FD; background: transparent; font-size: 11px;")
            self._info_grid.addWidget(key_label, row, col)
            self._info_grid.addWidget(val_label, row, col + 1)
            self._info_labels[name] = val_label

        details_card.content_layout.addLayout(self._info_grid)
        layout.addWidget(details_card, stretch=1)

    def _make_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setFont(JarvisTheme.font_body(10))
        label.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 2px;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _update(self) -> None:
        """Update all metrics."""
        # Gauges
        self._cpu_gauge.set_value(psutil.cpu_percent(interval=0))
        mem = psutil.virtual_memory()
        self._ram_gauge.set_value(mem.percent)
        self._ram_detail.setText(f"{mem.used / (1024**3):.1f} / {mem.total / (1024**3):.1f} GB")

        try:
            disk = psutil.disk_usage("/")
        except OSError:
            disk = psutil.disk_usage("C:\\")
        self._disk_gauge.set_value(disk.percent)
        self._disk_detail.setText(f"{disk.free / (1024**3):.0f} GB free")

        battery = psutil.sensors_battery()
        if battery:
            self._bat_gauge.set_value(battery.percent)
            status = "Charging" if battery.power_plugged else "On battery"
            self._bat_detail.setText(status)
        else:
            self._bat_gauge.set_value(100)
            self._bat_detail.setText("AC Power")

        # Info grid
        import platform
        self._info_labels["OS"].setText(f"{platform.system()} {platform.release()}")
        self._info_labels["Hostname"].setText(platform.node())
        self._info_labels["Cores"].setText(str(psutil.cpu_count()))
        self._info_labels["Processes"].setText(str(len(psutil.pids())))

        uptime_secs = psutil.time.time() - psutil.boot_time()
        hours = int(uptime_secs // 3600)
        mins = int((uptime_secs % 3600) // 60)
        self._info_labels["Uptime"].setText(f"{hours}h {mins}m")

        net = psutil.net_io_counters()
        self._info_labels["Network Sent"].setText(f"{net.bytes_sent / (1024**2):.0f} MB")
        self._info_labels["Network Recv"].setText(f"{net.bytes_recv / (1024**2):.0f} MB")

        try:
            import cpuinfo
            self._info_labels["CPU Model"].setText(cpuinfo.get_cpu_info().get("brand_raw", "N/A")[:40])
        except ImportError:
            self._info_labels["CPU Model"].setText(platform.processor()[:40] or "N/A")

    def _animate(self) -> None:
        for gauge in [self._cpu_gauge, self._ram_gauge, self._disk_gauge, self._bat_gauge]:
            gauge.animate_step()
            gauge.update()

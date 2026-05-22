"""
JARVIS System Monitor Widget — Real-time CPU/RAM/Battery gauges.
"""

from __future__ import annotations

import math

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout
from PyQt6.QtGui import QPainter, QColor, QPen, QConicalGradient, QFont
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF

import psutil

from ui.styles.theme import JarvisTheme


class CircularGauge(QWidget):
    """A circular gauge widget for displaying percentage values."""

    def __init__(self, label: str = "", size: int = 80, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._label = label
        self._value = 0.0
        self._target = 0.0
        self._size = size
        self._color = JarvisTheme.PRIMARY

    def set_value(self, value: float) -> None:
        self._target = max(0, min(100, value))

    def set_color(self, color: QColor) -> None:
        self._color = color

    def animate_step(self) -> None:
        """Smooth animation step."""
        self._value += (self._target - self._value) * 0.1

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        s = self._size
        center = QPointF(s / 2, s / 2)
        radius = s / 2 - 8
        arc_width = 4

        # Background arc
        pen = QPen(QColor(0, 212, 255, 20), arc_width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        rect = QRectF(8, 8, s - 16, s - 16)
        painter.drawArc(rect, 225 * 16, -270 * 16)

        # Value arc
        angle = int(self._value / 100 * 270)
        color = self._color
        if self._value > 80:
            color = JarvisTheme.WARNING
        if self._value > 90:
            color = JarvisTheme.ERROR

        pen = QPen(color, arc_width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, 225 * 16, -angle * 16)

        # Value text
        painter.setPen(JarvisTheme.TEXT_PRIMARY)
        painter.setFont(JarvisTheme.font_body(14))
        painter.drawText(
            QRectF(0, s * 0.25, s, s * 0.35),
            Qt.AlignmentFlag.AlignCenter,
            f"{int(self._value)}%",
        )

        # Label
        painter.setPen(JarvisTheme.TEXT_SECONDARY)
        painter.setFont(JarvisTheme.font_body(8))
        painter.drawText(
            QRectF(0, s * 0.55, s, s * 0.2),
            Qt.AlignmentFlag.AlignCenter,
            self._label,
        )

        painter.end()


class SystemMonitorWidget(QWidget):
    """Real-time system monitor with circular gauges."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

        # Update timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_metrics)
        self._timer.start(2000)  # Update every 2 seconds

        # Animation timer
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._animate)
        self._anim_timer.start(33)

        # Initial update
        self._update_metrics()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._cpu_gauge = CircularGauge("CPU", 80)
        self._ram_gauge = CircularGauge("RAM", 80)
        self._battery_gauge = CircularGauge("BAT", 80)

        layout.addWidget(self._cpu_gauge)
        layout.addWidget(self._ram_gauge)
        layout.addWidget(self._battery_gauge)

    def _update_metrics(self) -> None:
        """Fetch and update system metrics."""
        self._cpu_gauge.set_value(psutil.cpu_percent(interval=0))
        self._ram_gauge.set_value(psutil.virtual_memory().percent)

        battery = psutil.sensors_battery()
        if battery:
            self._battery_gauge.set_value(battery.percent)
            self._battery_gauge.set_color(
                JarvisTheme.SUCCESS if battery.power_plugged else JarvisTheme.PRIMARY
            )
        else:
            self._battery_gauge.set_value(100)
            self._battery_gauge._label = "AC"

    def _animate(self) -> None:
        """Smooth gauge animations."""
        self._cpu_gauge.animate_step()
        self._ram_gauge.animate_step()
        self._battery_gauge.animate_step()
        self._cpu_gauge.update()
        self._ram_gauge.update()
        self._battery_gauge.update()

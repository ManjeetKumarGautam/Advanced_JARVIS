"""
JARVIS Status Indicator — Animated AI status display.
"""

from __future__ import annotations

import math

from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtCore import Qt, QTimer, QPointF

from ui.styles.theme import JarvisTheme


class StatusDot(QWidget):
    """Animated pulsing status dot."""

    STATUS_COLORS = {
        "idle": QColor(0, 255, 136),      # Green
        "listening": QColor(0, 212, 255),   # Cyan
        "thinking": QColor(255, 184, 0),    # Gold
        "speaking": QColor(10, 132, 255),   # Blue
        "executing": QColor(255, 107, 0),   # Orange
        "error": QColor(255, 51, 102),      # Red
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(16, 16)
        self._status = "idle"
        self._phase = 0.0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._pulse)
        self._timer.start(50)

    def set_status(self, status: str) -> None:
        self._status = status
        self.update()

    def _pulse(self) -> None:
        self._phase += 0.1
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        color = self.STATUS_COLORS.get(self._status, self.STATUS_COLORS["idle"])
        center = QPointF(8, 8)
        pulse = math.sin(self._phase) * 0.3 + 0.7

        # Glow
        painter.setPen(Qt.PenStyle.NoPen)
        glow_color = QColor(color.red(), color.green(), color.blue(), int(30 * pulse))
        painter.setBrush(glow_color)
        painter.drawEllipse(center, 7, 7)

        # Dot
        alpha = int(180 + 75 * pulse)
        dot_color = QColor(color.red(), color.green(), color.blue(), alpha)
        painter.setBrush(dot_color)
        painter.drawEllipse(center, 4, 4)

        painter.end()


class StatusIndicator(QWidget):
    """AI status indicator with dot and text."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        self._dot = StatusDot()
        layout.addWidget(self._dot)

        self._label = QLabel("READY")
        self._label.setFont(JarvisTheme.font_body(11))
        self._label.setStyleSheet("color: #00FF88; background: transparent; letter-spacing: 1px;")
        layout.addWidget(self._label)

    def set_status(self, status: str, text: str = "") -> None:
        """Update the status indicator."""
        self._dot.set_status(status)

        display_text = text or status.upper()
        self._label.setText(display_text)

        color_map = {
            "idle": "#00FF88",
            "listening": "#00D4FF",
            "thinking": "#FFB800",
            "speaking": "#0A84FF",
            "executing": "#FF6B00",
            "error": "#FF3366",
        }
        color = color_map.get(status, "#00FF88")
        self._label.setStyleSheet(
            f"color: {color}; background: transparent; letter-spacing: 1px;"
        )

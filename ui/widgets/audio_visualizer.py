"""
JARVIS Audio Visualizer — Circular waveform visualizer inspired by Iron Man HUD.
"""

from __future__ import annotations

import math
import random

from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen, QRadialGradient, QConicalGradient
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF

from ui.styles.theme import JarvisTheme


class AudioVisualizer(QWidget):
    """Circular audio visualizer with animated waveform rings.

    Displays a pulsing circular waveform that responds to audio levels,
    inspired by Iron Man's arc reactor / JARVIS interface.
    """

    def __init__(self, parent=None, size: int = 200):
        super().__init__(parent)
        self._size = size
        self.setFixedSize(size, size)

        # Audio data
        self._audio_levels: list[float] = [0.0] * 64
        self._target_levels: list[float] = [0.0] * 64
        self._ring_rotation = 0.0
        self._pulse = 0.0
        self._is_active = False
        self._status_text = "READY"

        # Animation timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)
        self._timer.start(33)  # ~30 FPS

    def set_audio_level(self, level: float) -> None:
        """Set the current audio level (0.0 - 1.0)."""
        for i in range(len(self._target_levels)):
            variation = random.uniform(0.5, 1.5)
            self._target_levels[i] = min(1.0, level * variation)

    def set_active(self, active: bool) -> None:
        """Set whether the visualizer is actively processing."""
        self._is_active = active

    def set_status(self, text: str) -> None:
        """Set the center status text."""
        self._status_text = text.upper()

    def _animate(self) -> None:
        """Smooth animation step."""
        # Smooth interpolation of audio levels
        for i in range(len(self._audio_levels)):
            target = self._target_levels[i]
            self._audio_levels[i] += (target - self._audio_levels[i]) * 0.15
            # Decay
            self._target_levels[i] *= 0.95

        # Rotate rings
        self._ring_rotation += 0.5 if self._is_active else 0.2

        # Pulse animation
        self._pulse = (self._pulse + 0.03) % (2 * math.pi)

        # Idle animation
        if not self._is_active:
            for i in range(len(self._target_levels)):
                self._target_levels[i] = max(
                    self._target_levels[i],
                    0.05 + 0.03 * math.sin(self._pulse + i * 0.3),
                )

        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = QPointF(self._size / 2, self._size / 2)
        max_radius = self._size / 2 - 10

        # === Background glow ===
        glow = QRadialGradient(center, max_radius)
        glow.setColorAt(0, QColor(0, 212, 255, 15))
        glow.setColorAt(0.7, QColor(0, 212, 255, 5))
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(glow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, max_radius, max_radius)

        # === Outer ring (static) ===
        pen = QPen(QColor(0, 212, 255, 40), 1)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center, max_radius, max_radius)

        # === Audio waveform ring ===
        num_bars = len(self._audio_levels)
        inner_radius = max_radius * 0.55
        outer_base = max_radius * 0.65

        for i in range(num_bars):
            angle_deg = (360 / num_bars) * i + self._ring_rotation
            angle_rad = math.radians(angle_deg)

            level = self._audio_levels[i]
            bar_height = level * max_radius * 0.3

            x1 = center.x() + inner_radius * math.cos(angle_rad)
            y1 = center.y() + inner_radius * math.sin(angle_rad)
            x2 = center.x() + (outer_base + bar_height) * math.cos(angle_rad)
            y2 = center.y() + (outer_base + bar_height) * math.sin(angle_rad)

            alpha = int(100 + level * 155)
            color = QColor(0, 212, 255, alpha)
            pen = QPen(color, 2)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # === Inner ring (pulsing) ===
        pulse_offset = math.sin(self._pulse) * 3
        inner_ring_radius = inner_radius - 5 + pulse_offset
        pen = QPen(QColor(0, 212, 255, 60), 1.5)
        painter.setPen(pen)
        painter.drawEllipse(center, inner_ring_radius, inner_ring_radius)

        # === Center dot (arc reactor) ===
        core_radius = 8 + math.sin(self._pulse) * 2
        core_glow = QRadialGradient(center, core_radius * 2)
        core_glow.setColorAt(0, QColor(0, 212, 255, 200))
        core_glow.setColorAt(0.5, QColor(0, 212, 255, 50))
        core_glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(core_glow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(center, core_radius * 2, core_radius * 2)

        # Solid core
        painter.setBrush(QColor(0, 212, 255, 255))
        painter.drawEllipse(center, core_radius * 0.5, core_radius * 0.5)

        # === Rotating tick marks ===
        for i in range(12):
            angle = math.radians(30 * i + self._ring_rotation * 2)
            r1 = max_radius - 3
            r2 = max_radius - 8
            x1 = center.x() + r1 * math.cos(angle)
            y1 = center.y() + r1 * math.sin(angle)
            x2 = center.x() + r2 * math.cos(angle)
            y2 = center.y() + r2 * math.sin(angle)
            pen = QPen(QColor(0, 212, 255, 80), 1)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # === Status text ===
        painter.setPen(QColor(0, 212, 255, 180))
        painter.setFont(JarvisTheme.font_body(9))
        text_rect = QRectF(
            center.x() - 40,
            center.y() + inner_ring_radius * 0.3,
            80,
            20,
        )
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self._status_text)

        painter.end()

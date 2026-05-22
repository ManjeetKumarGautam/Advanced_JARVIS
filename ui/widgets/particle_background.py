"""
JARVIS Particle Background — Animated floating particle system.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtCore import Qt, QTimer, QPointF


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    radius: float
    alpha: int
    phase: float


class ParticleBackground(QWidget):
    """Animated floating particle background with connection lines.

    Creates a futuristic tech/holographic ambient background effect.
    """

    def __init__(self, parent=None, particle_count: int = 50):
        super().__init__(parent)
        self._particles: list[Particle] = []
        self._connection_distance = 120
        self._init_particles(particle_count)

        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_particles)
        self._timer.start(33)  # ~30 FPS

    def _init_particles(self, count: int) -> None:
        """Initialize particles with random positions and velocities."""
        for _ in range(count):
            self._particles.append(
                Particle(
                    x=random.uniform(0, 1920),
                    y=random.uniform(0, 1080),
                    vx=random.uniform(-0.3, 0.3),
                    vy=random.uniform(-0.3, 0.3),
                    radius=random.uniform(1, 3),
                    alpha=random.randint(30, 80),
                    phase=random.uniform(0, math.pi * 2),
                )
            )

    def _update_particles(self) -> None:
        """Update particle positions."""
        w, h = self.width(), self.height()
        if w == 0 or h == 0:
            return

        for p in self._particles:
            p.x += p.vx
            p.y += p.vy
            p.phase += 0.02

            # Wrap around edges
            if p.x < 0:
                p.x = w
            elif p.x > w:
                p.x = 0
            if p.y < 0:
                p.y = h
            elif p.y > h:
                p.y = 0

            # Pulsing alpha
            p.alpha = int(40 + 30 * math.sin(p.phase))

        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw connection lines
        for i, p1 in enumerate(self._particles):
            for p2 in self._particles[i + 1:]:
                dx = p1.x - p2.x
                dy = p1.y - p2.y
                dist = math.sqrt(dx * dx + dy * dy)

                if dist < self._connection_distance:
                    alpha = int((1 - dist / self._connection_distance) * 25)
                    pen = QPen(QColor(0, 212, 255, alpha), 0.5)
                    painter.setPen(pen)
                    painter.drawLine(QPointF(p1.x, p1.y), QPointF(p2.x, p2.y))

        # Draw particles
        for p in self._particles:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0, 212, 255, p.alpha))
            painter.drawEllipse(QPointF(p.x, p.y), p.radius, p.radius)

        painter.end()

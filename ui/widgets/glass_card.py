"""
JARVIS GlassCard Widget — Glassmorphism panel with frosted glass effect.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QGraphicsDropShadowEffect
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath
from PyQt6.QtCore import Qt, QRectF

from ui.styles.theme import JarvisTheme


class GlassCard(QFrame):
    """A glassmorphism card widget with semi-transparent background and glow border."""

    def __init__(
        self,
        parent=None,
        border_color: QColor | None = None,
        bg_opacity: int = 217,  # 0.85 * 255
        border_radius: int = 12,
        glow: bool = True,
    ):
        super().__init__(parent)
        self._border_color = border_color or JarvisTheme.GLASS_BORDER
        self._bg_color = QColor(13, 20, 35, bg_opacity)
        self._border_radius = border_radius

        self.setObjectName("glassCard")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Content layout
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(16, 16, 16, 16)
        self._layout.setSpacing(8)

        # Glow shadow
        if glow:
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0, 212, 255, 30))
            shadow.setOffset(0, 0)
            self.setGraphicsEffect(shadow)

    def paintEvent(self, event) -> None:
        """Custom paint for glassmorphism effect."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
        path = QPainterPath()
        path.addRoundedRect(rect, self._border_radius, self._border_radius)

        # Background
        painter.fillPath(path, QBrush(self._bg_color))

        # Border
        pen = QPen(self._border_color, 1)
        painter.setPen(pen)
        painter.drawPath(path)

        painter.end()

    @property
    def content_layout(self) -> QVBoxLayout:
        """Access the internal layout to add child widgets."""
        return self._layout

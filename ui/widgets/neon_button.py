"""
JARVIS Neon Button — Glowing cyberpunk-style button.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QPushButton, QGraphicsDropShadowEffect
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QFont
from PyQt6.QtCore import Qt, QRectF, QPropertyAnimation, pyqtProperty, QEasingCurve

from ui.styles.theme import JarvisTheme


class NeonButton(QPushButton):
    """A cyberpunk neon-glow button with hover animations."""

    def __init__(
        self,
        text: str = "",
        parent=None,
        color: QColor | None = None,
        icon_text: str = "",
    ):
        super().__init__(text, parent)
        self._color = color or JarvisTheme.PRIMARY
        self._icon_text = icon_text
        self._glow_intensity = 0.0
        self._hover = False

        self.setMinimumHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFont(JarvisTheme.font_body(13))

        # Glow animation
        self._glow_anim = QPropertyAnimation(self, b"glowIntensity")
        self._glow_anim.setDuration(200)
        self._glow_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)

        # Shadow effect
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(0)
        self._shadow.setColor(QColor(self._color.red(), self._color.green(), self._color.blue(), 0))
        self._shadow.setOffset(0, 0)
        self.setGraphicsEffect(self._shadow)

    def _get_glow_intensity(self) -> float:
        return self._glow_intensity

    def _set_glow_intensity(self, value: float) -> None:
        self._glow_intensity = value
        self._shadow.setBlurRadius(value * 25)
        self._shadow.setColor(
            QColor(self._color.red(), self._color.green(), self._color.blue(), int(value * 100))
        )
        self.update()

    glowIntensity = pyqtProperty(float, _get_glow_intensity, _set_glow_intensity)

    def enterEvent(self, event) -> None:
        self._hover = True
        self._glow_anim.setStartValue(self._glow_intensity)
        self._glow_anim.setEndValue(1.0)
        self._glow_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover = False
        self._glow_anim.setStartValue(self._glow_intensity)
        self._glow_anim.setEndValue(0.0)
        self._glow_anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(1, 1, self.width() - 2, self.height() - 2)
        path = QPainterPath()
        path.addRoundedRect(rect, 8, 8)

        # Background
        bg_alpha = int(25 + self._glow_intensity * 30)
        bg_color = QColor(self._color.red(), self._color.green(), self._color.blue(), bg_alpha)
        painter.fillPath(path, QBrush(bg_color))

        # Border
        border_alpha = int(80 + self._glow_intensity * 175)
        pen = QPen(QColor(self._color.red(), self._color.green(), self._color.blue(), border_alpha), 1.5)
        painter.setPen(pen)
        painter.drawPath(path)

        # Text
        painter.setPen(QPen(self._color if self._hover else JarvisTheme.TEXT_PRIMARY))
        painter.setFont(self.font())

        text = self._icon_text + "  " + self.text() if self._icon_text else self.text()
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)

        painter.end()

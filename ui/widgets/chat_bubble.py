"""
JARVIS Chat Bubble — Styled chat message widget.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout, QHBoxLayout
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath
from PyQt6.QtCore import Qt, QRectF

from ui.styles.theme import JarvisTheme


class ChatBubble(QFrame):
    """A single chat message bubble with role-based styling."""

    def __init__(self, message: str, role: str = "user", parent=None):
        super().__init__(parent)
        self._role = role
        self._message = message

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)

        # Message container
        container = QHBoxLayout()
        container.setSpacing(0)

        bubble = QFrame()
        bubble.setObjectName("chatBubbleInner")
        bubble_layout = QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(14, 10, 14, 10)

        # Role label
        role_label = QLabel("You" if self._role == "user" else "JARVIS")
        role_label.setFont(JarvisTheme.font_body(10))
        if self._role == "user":
            role_label.setStyleSheet("color: #7B8FA3; background: transparent;")
        else:
            role_label.setStyleSheet("color: #00D4FF; background: transparent;")
        bubble_layout.addWidget(role_label)

        # Message text
        msg_label = QLabel(self._message)
        msg_label.setWordWrap(True)
        msg_label.setFont(JarvisTheme.font_body(13))
        msg_label.setStyleSheet("color: #E8F4FD; background: transparent;")
        msg_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        bubble_layout.addWidget(msg_label)

        # Alignment
        if self._role == "user":
            container.addStretch()
            container.addWidget(bubble)
            bubble.setMaximumWidth(500)
            bubble.setStyleSheet(
                "background: rgba(0, 212, 255, 0.08); "
                "border: 1px solid rgba(0, 212, 255, 0.15); "
                "border-radius: 12px;"
            )
        else:
            container.addWidget(bubble)
            container.addStretch()
            bubble.setMaximumWidth(600)
            bubble.setStyleSheet(
                "background: rgba(13, 20, 35, 0.85); "
                "border: 1px solid rgba(0, 212, 255, 0.1); "
                "border-radius: 12px;"
            )

        layout.addLayout(container)

"""
JARVIS Chat Page — Full chat interface with message history and input.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QScrollArea, QFrame, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QKeyEvent

from ui.styles.theme import JarvisTheme
from ui.widgets.glass_card import GlassCard
from ui.widgets.chat_bubble import ChatBubble
from ui.widgets.neon_button import NeonButton


class ChatPage(QWidget):
    """Chat interface page with message history and text input."""

    message_sent = pyqtSignal(str)  # Emitted when user sends a message

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("CHAT WITH JARVIS")
        title.setFont(JarvisTheme.font_body(12))
        title.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 2px;")
        header.addWidget(title)

        header.addStretch()

        new_chat_btn = NeonButton("New Chat", icon_text="✨")
        new_chat_btn.setFixedWidth(140)
        new_chat_btn.clicked.connect(self.clear_messages)
        header.addWidget(new_chat_btn)

        layout.addLayout(header)

        # Chat area (scrollable)
        chat_card = GlassCard(glow=False, bg_opacity=180)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QWidget#scrollContent { background: transparent; }"
        )

        self._messages_container = QWidget()
        self._messages_container.setObjectName("scrollContent")
        self._messages_layout = QVBoxLayout(self._messages_container)
        self._messages_layout.setContentsMargins(8, 8, 8, 8)
        self._messages_layout.setSpacing(4)
        self._messages_layout.addStretch()

        self._scroll.setWidget(self._messages_container)
        chat_card.content_layout.addWidget(self._scroll)

        layout.addWidget(chat_card, stretch=1)

        # Input area
        input_card = GlassCard(bg_opacity=230)
        input_layout = QHBoxLayout()
        input_layout.setSpacing(12)

        # Mic button
        self._mic_btn = NeonButton("", icon_text="🎤")
        self._mic_btn.setFixedSize(44, 44)
        self._mic_btn.setToolTip("Voice input")
        input_layout.addWidget(self._mic_btn)

        # Text input
        self._input = QLineEdit()
        self._input.setPlaceholderText("Type a message or speak to JARVIS...")
        self._input.setFont(JarvisTheme.font_body(14))
        self._input.setMinimumHeight(44)
        self._input.returnPressed.connect(self._on_send)
        input_layout.addWidget(self._input)

        # Send button
        self._send_btn = NeonButton("Send", icon_text="➤")
        self._send_btn.setFixedWidth(100)
        self._send_btn.clicked.connect(self._on_send)
        input_layout.addWidget(self._send_btn)

        input_card.content_layout.addLayout(input_layout)
        layout.addWidget(input_card)

    def _on_send(self) -> None:
        """Handle send button click."""
        text = self._input.text().strip()
        if not text:
            return

        self.add_message(text, "user")
        self._input.clear()
        self.message_sent.emit(text)

    def add_message(self, message: str, role: str = "user") -> None:
        """Add a chat message bubble to the display."""
        bubble = ChatBubble(message, role)

        # Insert before the stretch
        count = self._messages_layout.count()
        self._messages_layout.insertWidget(count - 1, bubble)

        # Scroll to bottom
        self._scroll.verticalScrollBar().setValue(
            self._scroll.verticalScrollBar().maximum()
        )

    def add_streaming_message(self, chunk: str) -> None:
        """Append to the latest assistant message (for streaming)."""
        # Find the last assistant bubble or create one
        count = self._messages_layout.count()
        if count > 1:
            last_widget = self._messages_layout.itemAt(count - 2).widget()
            if isinstance(last_widget, ChatBubble) and last_widget._role == "assistant":
                # Update existing bubble's text
                msg_label = last_widget.findChildren(QLabel)
                if len(msg_label) > 1:
                    current = msg_label[1].text()
                    msg_label[1].setText(current + chunk)
                    self._scroll.verticalScrollBar().setValue(
                        self._scroll.verticalScrollBar().maximum()
                    )
                    return

        # Create new assistant bubble
        self.add_message(chunk, "assistant")

    def clear_messages(self) -> None:
        """Clear all messages."""
        while self._messages_layout.count() > 1:
            item = self._messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def set_input_enabled(self, enabled: bool) -> None:
        """Enable or disable the input."""
        self._input.setEnabled(enabled)
        self._send_btn.setEnabled(enabled)

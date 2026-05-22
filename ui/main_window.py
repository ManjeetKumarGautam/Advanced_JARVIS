"""
JARVIS Main Window — Frameless, futuristic holographic-style main window.
"""

from __future__ import annotations

import json
import asyncio
from pathlib import Path
from typing import Any

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QLabel, QPushButton, QApplication
)
from PyQt6.QtGui import QPainter, QColor, QPen, QIcon
from PyQt6.QtCore import Qt, QPoint, QThread, pyqtSignal, pyqtSlot, QUrl
from PyQt6.QtNetwork import QNetworkAccessManager

from ui.styles.theme import JarvisTheme
from ui.widgets.sidebar import Sidebar
from ui.widgets.particle_background import ParticleBackground
from ui.pages.home import HomePage
from ui.pages.chat import ChatPage
from ui.pages.system import SystemPage
from ui.pages.settings import SettingsPage


class NetworkWorker(QThread):
    """Worker thread for sending messages to the backend."""

    response_received = pyqtSignal(str)
    stream_chunk = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, backend_url: str) -> None:
        super().__init__()
        self._backend_url = backend_url
        self._message = ""

    def set_message(self, message: str) -> None:
        self._message = message

    def run(self) -> None:
        """Send message to backend and get response."""
        try:
            import httpx

            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    f"{self._backend_url}/api/v1/chat/message",
                    json={"content": self._message},
                )
                response.raise_for_status()
                data = response.json()

                ai_response = data.get("response", "No response received.")
                self.response_received.emit(ai_response)

        except Exception as e:
            self.error_occurred.emit(str(e))


class MainWindow(QMainWindow):
    """JARVIS main application window with holographic UI."""

    def __init__(self, backend_url: str = "http://127.0.0.1:8741"):
        super().__init__()
        self._backend_url = backend_url
        self._drag_position: QPoint | None = None

        self._setup_window()
        self._setup_ui()

        # Network worker
        self._worker = NetworkWorker(backend_url)
        self._worker.response_received.connect(self._on_response)
        self._worker.error_occurred.connect(self._on_error)

    def _setup_window(self) -> None:
        """Configure the frameless, transparent window."""
        self.setWindowTitle("J.A.R.V.I.S.")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)

        # Window flags for modern frameless look
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowMinMaxButtonsHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def _setup_ui(self) -> None:
        """Build the main UI layout."""
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        # Root layout
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Main container (holds everything)
        main_container = QWidget()
        main_container.setObjectName("mainContainer")

        # Stack: particle background + content
        main_layout = QHBoxLayout(main_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Particle background (rendered behind everything)
        self._particles = ParticleBackground(main_container)
        self._particles.lower()

        # === Title Bar (custom) ===
        title_bar_layout = QVBoxLayout()
        title_bar = QWidget()
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("background: rgba(10, 14, 23, 0.95);")

        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(16, 0, 8, 0)

        # Title
        tb_title = QLabel("J.A.R.V.I.S.")
        tb_title.setFont(JarvisTheme.font_body(11))
        tb_title.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 2px;")
        tb_layout.addWidget(tb_title)
        tb_layout.addStretch()

        # Window controls
        for text, action, color in [
            ("─", self.showMinimized, "#7B8FA3"),
            ("□", self._toggle_maximize, "#7B8FA3"),
            ("✕", self.close, "#FF3366"),
        ]:
            btn = QPushButton(text)
            btn.setFixedSize(36, 28)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {color};
                    border: none;
                    font-size: 14px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background: rgba(255, 255, 255, 0.1);
                    border-radius: 4px;
                }}
            """)
            btn.clicked.connect(action)
            tb_layout.addWidget(btn)

        # === Sidebar ===
        self._sidebar = Sidebar()
        self._sidebar.page_changed.connect(self._on_page_changed)
        main_layout.addWidget(self._sidebar)

        # === Content area ===
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(title_bar)

        # Stacked pages
        self._pages = QStackedWidget()
        self._home_page = HomePage()
        self._chat_page = ChatPage()
        self._system_page = SystemPage()
        self._settings_page = SettingsPage()

        self._pages.addWidget(self._home_page)    # 0
        self._pages.addWidget(self._chat_page)     # 1
        self._pages.addWidget(self._system_page)   # 2
        self._pages.addWidget(self._settings_page) # 3

        # Connect chat signals
        self._chat_page.message_sent.connect(self._on_message_sent)

        content_layout.addWidget(self._pages)
        main_layout.addLayout(content_layout)

        root_layout.addWidget(main_container)

    def _toggle_maximize(self) -> None:
        """Toggle between maximized and normal window state."""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def _on_page_changed(self, page_id: str) -> None:
        """Handle sidebar navigation."""
        page_map = {
            "home": 0,
            "chat": 1,
            "system": 2,
            "settings": 3,
        }
        index = page_map.get(page_id, 0)
        self._pages.setCurrentIndex(index)

    def _on_message_sent(self, message: str) -> None:
        """Handle when user sends a chat message."""
        self._chat_page.set_input_enabled(False)

        # Update visualizer
        self._home_page.visualizer.set_active(True)
        self._home_page.visualizer.set_status("THINKING")
        self._home_page.status_indicator.set_status("thinking", "Processing...")

        # Send to backend
        self._worker.set_message(message)
        self._worker.start()

    @pyqtSlot(str)
    def _on_response(self, response: str) -> None:
        """Handle AI response from backend."""
        self._chat_page.add_message(response, "assistant")
        self._chat_page.set_input_enabled(True)

        self._home_page.visualizer.set_active(False)
        self._home_page.visualizer.set_status("READY")
        self._home_page.status_indicator.set_status("idle", "READY")

    @pyqtSlot(str)
    def _on_error(self, error: str) -> None:
        """Handle backend error."""
        self._chat_page.add_message(
            f"I apologize, sir. I encountered an error: {error}", "assistant"
        )
        self._chat_page.set_input_enabled(True)

        self._home_page.visualizer.set_active(False)
        self._home_page.visualizer.set_status("ERROR")
        self._home_page.status_indicator.set_status("error", error[:50])

    # === Frameless window dragging ===
    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_position:
            self.move(event.globalPosition().toPoint() - self._drag_position)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        self._drag_position = None

    def paintEvent(self, event) -> None:
        """Paint the main window background."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Main background with subtle border
        rect = self.rect()
        painter.fillRect(rect, QColor(10, 14, 23, 250))

        # Top border glow line
        pen = QPen(QColor(0, 212, 255, 60), 1)
        painter.setPen(pen)
        painter.drawLine(0, 0, rect.width(), 0)

        painter.end()

    def resizeEvent(self, event) -> None:
        """Resize the particle background to match window."""
        super().resizeEvent(event)
        if hasattr(self, '_particles'):
            self._particles.setGeometry(self.rect())

    def keyPressEvent(self, event) -> None:
        """Handle keyboard shortcuts."""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        elif event.key() == Qt.Key.Key_F11:
            self._toggle_maximize()
        super().keyPressEvent(event)

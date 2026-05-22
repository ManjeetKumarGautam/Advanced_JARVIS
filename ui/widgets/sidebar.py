"""
JARVIS Sidebar — Futuristic navigation sidebar with icon buttons.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton, QWidget, QSpacerItem, QSizePolicy
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QFont
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QRectF

from ui.styles.theme import JarvisTheme


class SidebarButton(QPushButton):
    """A sidebar navigation button with icon and tooltip."""

    def __init__(self, icon_text: str, tooltip: str, parent=None):
        super().__init__(parent)
        self._icon_text = icon_text
        self._is_selected = False

        self.setFixedSize(48, 48)
        self.setToolTip(tooltip)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_selected(self, selected: bool) -> None:
        self._is_selected = selected
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(2, 2, self.width() - 4, self.height() - 4)
        path = QPainterPath()
        path.addRoundedRect(rect, 10, 10)

        # Background
        if self._is_selected:
            painter.fillPath(path, QBrush(QColor(0, 212, 255, 30)))
            # Selection indicator
            indicator = QPainterPath()
            indicator.addRoundedRect(QRectF(0, 10, 3, 28), 1.5, 1.5)
            painter.fillPath(indicator, QBrush(JarvisTheme.PRIMARY))
        elif self.underMouse():
            painter.fillPath(path, QBrush(QColor(0, 212, 255, 15)))

        # Icon text (emoji)
        painter.setPen(
            QPen(JarvisTheme.PRIMARY if self._is_selected else JarvisTheme.TEXT_SECONDARY)
        )
        painter.setFont(QFont("Segoe UI Emoji", 18))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._icon_text)

        painter.end()


class Sidebar(QFrame):
    """Futuristic navigation sidebar."""

    page_changed = pyqtSignal(str)

    PAGES = [
        ("🏠", "Home", "home"),
        ("💬", "Chat", "chat"),
        ("📊", "System", "system"),
        ("⚙️", "Settings", "settings"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(JarvisTheme.SIDEBAR_WIDTH)
        self.setObjectName("sidebar")

        self._buttons: dict[str, SidebarButton] = {}
        self._current_page = "home"

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Logo
        logo = QLabel("J")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFont(JarvisTheme.font_display(20))
        logo.setStyleSheet("color: #00D4FF; background: transparent;")
        logo.setFixedHeight(48)
        layout.addWidget(logo)

        layout.addSpacing(20)

        # Navigation buttons
        for icon, tooltip, page_id in self.PAGES:
            btn = SidebarButton(icon, tooltip)
            btn.clicked.connect(lambda checked, pid=page_id: self._on_page_clicked(pid))
            self._buttons[page_id] = btn
            layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Spacer
        layout.addItem(QSpacerItem(0, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        # Set initial selection
        self._buttons["home"].set_selected(True)

    def _on_page_clicked(self, page_id: str) -> None:
        if page_id == self._current_page:
            return

        # Deselect previous
        if self._current_page in self._buttons:
            self._buttons[self._current_page].set_selected(False)

        # Select new
        self._current_page = page_id
        self._buttons[page_id].set_selected(True)

        self.page_changed.emit(page_id)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background
        painter.fillRect(self.rect(), QColor(10, 14, 23, 240))

        # Right border line
        pen = QPen(QColor(0, 212, 255, 30), 1)
        painter.setPen(pen)
        painter.drawLine(self.width() - 1, 0, self.width() - 1, self.height())

        painter.end()

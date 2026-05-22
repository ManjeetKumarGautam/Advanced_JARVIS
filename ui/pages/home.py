"""
JARVIS Home Page — Dashboard with audio visualizer and quick stats.
"""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer

from ui.styles.theme import JarvisTheme
from ui.widgets.glass_card import GlassCard
from ui.widgets.audio_visualizer import AudioVisualizer
from ui.widgets.system_monitor import SystemMonitorWidget
from ui.widgets.status_indicator import StatusIndicator


class HomePage(QWidget):
    """JARVIS Home Dashboard page."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

        # Clock timer
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(1000)
        self._update_clock()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # === Header ===
        header = QHBoxLayout()

        title_container = QVBoxLayout()
        title = QLabel("J.A.R.V.I.S.")
        title.setFont(JarvisTheme.font_display(28))
        title.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 3px;")
        title_container.addWidget(title)

        subtitle = QLabel("Just A Rather Very Intelligent System")
        subtitle.setFont(JarvisTheme.font_body(12))
        subtitle.setStyleSheet("color: #7B8FA3; background: transparent;")
        title_container.addWidget(subtitle)

        header.addLayout(title_container)
        header.addStretch()

        # Clock
        clock_container = QVBoxLayout()
        clock_container.setAlignment(Qt.AlignmentFlag.AlignRight)

        self._time_label = QLabel()
        self._time_label.setFont(JarvisTheme.font_display(20))
        self._time_label.setStyleSheet("color: #E8F4FD; background: transparent;")
        self._time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        clock_container.addWidget(self._time_label)

        self._date_label = QLabel()
        self._date_label.setFont(JarvisTheme.font_body(11))
        self._date_label.setStyleSheet("color: #7B8FA3; background: transparent;")
        self._date_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        clock_container.addWidget(self._date_label)

        header.addLayout(clock_container)
        layout.addLayout(header)

        # === Center: Audio Visualizer ===
        center_card = GlassCard()
        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._visualizer = AudioVisualizer(size=220)
        center_layout.addWidget(self._visualizer, alignment=Qt.AlignmentFlag.AlignCenter)

        # Status indicator
        self._status = StatusIndicator()
        center_layout.addWidget(self._status, alignment=Qt.AlignmentFlag.AlignCenter)

        # Greeting
        self._greeting = QLabel("How may I assist you today, sir?")
        self._greeting.setFont(JarvisTheme.font_body(14))
        self._greeting.setStyleSheet("color: #7B8FA3; background: transparent;")
        self._greeting.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self._greeting)

        center_card.content_layout.addLayout(center_layout)
        layout.addWidget(center_card, stretch=1)

        # === Bottom: Quick Stats ===
        stats_row = QHBoxLayout()
        stats_row.setSpacing(16)

        # System Monitor Card
        sys_card = GlassCard()
        sys_card.content_layout.addWidget(
            self._make_card_title("SYSTEM STATUS")
        )
        self._sys_monitor = SystemMonitorWidget()
        sys_card.content_layout.addWidget(self._sys_monitor)
        stats_row.addWidget(sys_card)

        # Quick Info Card
        info_card = GlassCard()
        info_card.content_layout.addWidget(self._make_card_title("QUICK INFO"))
        
        self._info_items = QVBoxLayout()
        self._info_items.setSpacing(6)
        
        self._add_info_item("Platform", self._get_platform())
        self._add_info_item("Python", self._get_python_version())
        self._add_info_item("Status", "All Systems Online")
        
        info_card.content_layout.addLayout(self._info_items)
        stats_row.addWidget(info_card)

        layout.addLayout(stats_row)

    def _make_card_title(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setFont(JarvisTheme.font_body(10))
        label.setStyleSheet(
            "color: #00D4FF; background: transparent; letter-spacing: 2px;"
        )
        return label

    def _add_info_item(self, key: str, value: str) -> None:
        row = QHBoxLayout()
        key_label = QLabel(key)
        key_label.setFont(JarvisTheme.font_body(11))
        key_label.setStyleSheet("color: #7B8FA3; background: transparent;")

        val_label = QLabel(value)
        val_label.setFont(JarvisTheme.font_body(11))
        val_label.setStyleSheet("color: #E8F4FD; background: transparent;")

        row.addWidget(key_label)
        row.addStretch()
        row.addWidget(val_label)
        self._info_items.addLayout(row)

    def _update_clock(self) -> None:
        now = datetime.now()
        self._time_label.setText(now.strftime("%H:%M:%S"))
        self._date_label.setText(now.strftime("%A, %B %d, %Y"))

    def _get_platform(self) -> str:
        import platform
        return f"{platform.system()} {platform.release()}"

    def _get_python_version(self) -> str:
        import sys
        return f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

    @property
    def visualizer(self) -> AudioVisualizer:
        return self._visualizer

    @property
    def status_indicator(self) -> StatusIndicator:
        return self._status

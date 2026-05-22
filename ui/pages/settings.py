"""
JARVIS Settings Page — Configuration interface.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QCheckBox, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt

from ui.styles.theme import JarvisTheme
from ui.widgets.glass_card import GlassCard
from ui.widgets.neon_button import NeonButton


class SettingsPage(QWidget):
    """Settings configuration page."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("SETTINGS")
        title.setFont(JarvisTheme.font_body(12))
        title.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 2px;")
        layout.addWidget(title)

        # AI Settings
        ai_card = GlassCard()
        ai_card.content_layout.addWidget(self._section_label("AI CONFIGURATION"))
        
        self._add_setting(ai_card, "Gemini Model", QComboBox(), "gemini_model")
        model_combo = ai_card.findChild(QComboBox)
        if model_combo:
            model_combo.addItems(["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"])
        
        temp_input = QLineEdit("0.7")
        temp_input.setMaximumWidth(100)
        self._add_setting(ai_card, "Temperature", temp_input, "temperature")
        
        layout.addWidget(ai_card)

        # Voice Settings
        voice_card = GlassCard()
        voice_card.content_layout.addWidget(self._section_label("VOICE"))
        
        tts_combo = QComboBox()
        tts_combo.addItems(["edge-tts", "elevenlabs"])
        self._add_setting(voice_card, "TTS Engine", tts_combo, "tts_engine")
        
        voice_combo = QComboBox()
        voice_combo.addItems(["en-US-GuyNeural", "en-US-JennyNeural", "en-GB-RyanNeural"])
        self._add_setting(voice_card, "Voice", voice_combo, "voice")
        
        whisper_combo = QComboBox()
        whisper_combo.addItems(["tiny", "base", "small", "medium", "large"])
        self._add_setting(voice_card, "Whisper Model", whisper_combo, "whisper_model")
        
        layout.addWidget(voice_card)

        # Appearance
        appearance_card = GlassCard()
        appearance_card.content_layout.addWidget(self._section_label("APPEARANCE"))
        
        particles_check = QCheckBox("Enable particle background")
        particles_check.setChecked(True)
        particles_check.setStyleSheet("color: #E8F4FD; background: transparent;")
        appearance_card.content_layout.addWidget(particles_check)
        
        animations_check = QCheckBox("Enable animations")
        animations_check.setChecked(True)
        animations_check.setStyleSheet("color: #E8F4FD; background: transparent;")
        appearance_card.content_layout.addWidget(animations_check)
        
        layout.addWidget(appearance_card)

        layout.addStretch()

        # Save button
        save_btn = NeonButton("Save Settings", icon_text="💾")
        save_btn.setFixedWidth(200)
        layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def _section_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setFont(JarvisTheme.font_body(10))
        label.setStyleSheet("color: #00D4FF; background: transparent; letter-spacing: 2px;")
        return label

    def _add_setting(self, card: GlassCard, label_text: str, widget: QWidget, key: str) -> None:
        row = QHBoxLayout()
        label = QLabel(label_text)
        label.setFont(JarvisTheme.font_body(12))
        label.setStyleSheet("color: #E8F4FD; background: transparent;")
        label.setMinimumWidth(140)
        row.addWidget(label)
        row.addWidget(widget)
        card.content_layout.addLayout(row)

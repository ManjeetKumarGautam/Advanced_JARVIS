"""
JARVIS Theme Engine — Colors, fonts, and design tokens for the futuristic UI.
"""

from __future__ import annotations

from PyQt6.QtGui import QColor, QFont, QLinearGradient, QRadialGradient
from PyQt6.QtCore import QPointF


class JarvisTheme:
    """Iron Man / JARVIS inspired design system."""

    # === Primary Colors ===
    PRIMARY = QColor(0, 212, 255)          # #00D4FF — Neon Cyan
    PRIMARY_DIM = QColor(0, 153, 204)      # #0099CC
    PRIMARY_GLOW = QColor(0, 212, 255, 80) # Glow effect

    # === Secondary Colors ===
    SECONDARY = QColor(10, 132, 255)       # #0A84FF — Electric Blue
    ACCENT_GOLD = QColor(255, 184, 0)      # #FFB800 — Arc Reactor Gold
    ACCENT_ORANGE = QColor(255, 107, 0)    # #FF6B00 — Energy Orange

    # === Background Colors ===
    BG_DARK = QColor(10, 14, 23)           # #0A0E17 — Deep Space
    BG_CARD = QColor(13, 20, 35)           # #0D1423 — Card
    BG_SURFACE = QColor(17, 24, 39)        # #111827 — Surface
    BG_ELEVATED = QColor(26, 35, 50)       # #1A2332 — Elevated

    # === Text Colors ===
    TEXT_PRIMARY = QColor(232, 244, 253)   # #E8F4FD
    TEXT_SECONDARY = QColor(123, 143, 163) # #7B8FA3
    TEXT_MUTED = QColor(74, 85, 104)       # #4A5568

    # === Status Colors ===
    SUCCESS = QColor(0, 255, 136)          # #00FF88
    ERROR = QColor(255, 51, 102)           # #FF3366
    WARNING = QColor(255, 184, 0)          # #FFB800

    # === Glass Effect ===
    GLASS_BG = QColor(13, 20, 35, 217)    # rgba(13,20,35,0.85)
    GLASS_BORDER = QColor(0, 212, 255, 38) # rgba(0,212,255,0.15)

    # === Fonts ===
    @staticmethod
    def font_heading(size: int = 18) -> QFont:
        font = QFont("Rajdhani", size)
        font.setWeight(QFont.Weight.Bold)
        return font

    @staticmethod
    def font_body(size: int = 13) -> QFont:
        font = QFont("Segoe UI", size)
        font.setWeight(QFont.Weight.Normal)
        return font

    @staticmethod
    def font_mono(size: int = 12) -> QFont:
        font = QFont("Consolas", size)
        return font

    @staticmethod
    def font_display(size: int = 24) -> QFont:
        font = QFont("Orbitron", size)
        font.setWeight(QFont.Weight.Bold)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2)
        return font

    # === Gradients ===
    @staticmethod
    def gradient_primary() -> QLinearGradient:
        gradient = QLinearGradient(0, 0, 1, 0)
        gradient.setCoordinateMode(QLinearGradient.CoordinateMode.ObjectBoundingMode)
        gradient.setColorAt(0, QColor(0, 212, 255))
        gradient.setColorAt(1, QColor(10, 132, 255))
        return gradient

    @staticmethod
    def gradient_gold() -> QLinearGradient:
        gradient = QLinearGradient(0, 0, 1, 0)
        gradient.setCoordinateMode(QLinearGradient.CoordinateMode.ObjectBoundingMode)
        gradient.setColorAt(0, QColor(255, 184, 0))
        gradient.setColorAt(1, QColor(255, 107, 0))
        return gradient

    @staticmethod
    def gradient_glow(center: QPointF, radius: float) -> QRadialGradient:
        gradient = QRadialGradient(center, radius)
        gradient.setColorAt(0, QColor(0, 212, 255, 60))
        gradient.setColorAt(0.5, QColor(0, 212, 255, 20))
        gradient.setColorAt(1, QColor(0, 212, 255, 0))
        return gradient

    # === Constants ===
    BORDER_RADIUS = 12
    GLASS_BORDER_WIDTH = 1
    ANIMATION_DURATION = 300  # ms
    SIDEBAR_WIDTH = 72
    SIDEBAR_EXPANDED = 240

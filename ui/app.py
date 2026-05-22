"""
JARVIS UI Application — PyQt6 entry point.

Initializes the QApplication, loads themes, and launches the main window.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_ui(backend_url: str = "http://127.0.0.1:8741") -> None:
    """Launch the JARVIS PyQt6 application."""
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QFont, QFontDatabase, QIcon
    from PyQt6.QtCore import Qt

    # High DPI support
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"

    app = QApplication(sys.argv)
    app.setApplicationName("J.A.R.V.I.S.")
    app.setOrganizationName("JARVIS AI")
    app.setApplicationVersion("1.0.0")

    # Load QSS theme
    qss_path = Path(__file__).parent / "styles" / "jarvis_dark.qss"
    if qss_path.exists():
        with open(qss_path, "r") as f:
            app.setStyleSheet(f.read())

    # Load custom fonts
    fonts_dir = Path(__file__).parent / "assets" / "fonts"
    if fonts_dir.exists():
        for font_file in fonts_dir.glob("*.ttf"):
            QFontDatabase.addApplicationFont(str(font_file))

    # Set default font
    default_font = QFont("Segoe UI", 12)
    app.setFont(default_font)

    # Create and show main window
    from ui.main_window import MainWindow

    window = MainWindow(backend_url=backend_url)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    run_ui()

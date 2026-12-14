"""Ball Annotator: manual bounding-box annotation with track IDs.

Usage:  python main.py [frames_folder_or_folder_of_sequences]
"""
import sys

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from window import MainWindow


def dark_palette() -> QPalette:
    p = QPalette()
    for role, c in [
        (QPalette.Window, "#2b2d31"), (QPalette.WindowText, "#e6e6e6"),
        (QPalette.Base, "#1f2023"), (QPalette.AlternateBase, "#2b2d31"),
        (QPalette.Text, "#e6e6e6"), (QPalette.Button, "#36383d"),
        (QPalette.ButtonText, "#e6e6e6"), (QPalette.Highlight, "#0a84ff"),
        (QPalette.HighlightedText, "#ffffff"), (QPalette.ToolTipBase, "#36383d"),
        (QPalette.ToolTipText, "#e6e6e6"), (QPalette.PlaceholderText, "#8a8a8a"),
    ]:
        p.setColor(role, QColor(c))
    p.setColor(QPalette.Disabled, QPalette.ButtonText, QColor("#777"))
    p.setColor(QPalette.Disabled, QPalette.Text, QColor("#777"))
    return p


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Ball Annotator")
    app.setStyle("Fusion")
    app.setPalette(dark_palette())
    app.setStyleSheet("""
        QToolBar { spacing: 4px; padding: 3px; }
        QToolButton { padding: 4px 8px; border-radius: 4px; }
        QToolButton:checked { background: #0a84ff; color: white; }
        QToolButton:hover:!checked { background: #44474d; }
        QListWidget { font-family: Consolas, 'DejaVu Sans Mono', monospace; }
        QDockWidget::title { padding: 4px; background: #36383d; }
    """)
    win = MainWindow(sys.argv[1] if len(sys.argv) > 1 else None)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

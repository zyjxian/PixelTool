import os
import sys

from PyQt6.QtWidgets import QApplication

from src.ui.main_window import MainWindow


def main():
    # Windows 高分屏适配
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

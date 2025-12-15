import sys
from PyQt5.QtWidgets import QApplication

from src.ui.app import MainWindow, exception_hook

if __name__ == '__main__':
    app = QApplication(sys.argv)
    sys.excepthook = exception_hook

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
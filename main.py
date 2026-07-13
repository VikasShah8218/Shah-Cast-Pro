import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon

from src.core.config import asset_path, LOGO_FILE
from src.ui.theme import apply_dark_app_palette, enable_windows_dark_title_bar
from src.ui.main_window import BroadcasterWindow

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    apply_dark_app_palette(app)
    
    logo_path = asset_path(LOGO_FILE)
    app.setWindowIcon(QIcon(logo_path))
    
    win = BroadcasterWindow()
    win.show()
    
    enable_windows_dark_title_bar(win)
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

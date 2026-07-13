import sys
from PyQt5.QtGui import QColor, QPalette

def apply_dark_app_palette(app):
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#111114"))
    palette.setColor(QPalette.WindowText, QColor("#e0e0e0"))
    palette.setColor(QPalette.Base, QColor("#18181c"))
    palette.setColor(QPalette.AlternateBase, QColor("#1f1f24"))
    palette.setColor(QPalette.ToolTipBase, QColor("#24242a"))
    palette.setColor(QPalette.ToolTipText, QColor("#f0f0f0"))
    palette.setColor(QPalette.Text, QColor("#e0e0e0"))
    palette.setColor(QPalette.Button, QColor("#1c1c20"))
    palette.setColor(QPalette.ButtonText, QColor("#e0e0e0"))
    palette.setColor(QPalette.Highlight, QColor("#00c87a"))
    palette.setColor(QPalette.HighlightedText, QColor("#111114"))
    app.setPalette(palette)


def enable_windows_dark_title_bar(widget):
    if sys.platform != "win32":
        return

    try:
        import ctypes

        hwnd = int(widget.winId())
        value = ctypes.c_int(1)
        # Windows 11/modern Windows 10 uses 20; older Windows 10 builds use 19.
        for attribute in (20, 19):
            result = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd,
                attribute,
                ctypes.byref(value),
                ctypes.sizeof(value),
            )
            if result == 0:
                break
    except Exception:
        pass

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPainter, QLinearGradient, QBrush
from PyQt5.QtWidgets import QWidget, QHBoxLayout, QCheckBox, QLabel, QSlider

from ..core.utils import CATEGORY_ICON

class VUMeter(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.level = 0.0
        self.setFixedHeight(10)
        self.setMinimumWidth(120)

    def set_level(self, v):
        self.level = max(0.0, min(1.0, v))
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        # background
        p.setBrush(QBrush(QColor(30, 30, 35)))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(0, 0, w, h, 4, 4)
        # fill
        fill_w = int(w * self.level)
        if fill_w > 0:
            grad = QLinearGradient(0, 0, w, 0)
            grad.setColorAt(0.0, QColor(0, 200, 120))
            grad.setColorAt(0.6, QColor(255, 210, 0))
            grad.setColorAt(1.0, QColor(255, 60, 60))
            p.setBrush(QBrush(grad))
            p.drawRoundedRect(0, 0, fill_w, h, 4, 4)


class OutputDeviceRow(QWidget):
    """One row in the output list: checkbox + name + volume slider"""
    def __init__(self, device, parent=None):
        super().__init__(parent)
        self.device = device
        self._build()

    def _build(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 6, 10, 6)
        lay.setSpacing(10)

        self.check = QCheckBox()
        self.check.setFixedWidth(18)
        lay.addWidget(self.check)

        icon = CATEGORY_ICON.get(self.device["category"], "◆")
        icon_lbl = QLabel(icon)
        icon_lbl.setFixedWidth(18)
        icon_lbl.setStyleSheet("color: #666; font-size: 13px;")
        lay.addWidget(icon_lbl)

        name_lbl = QLabel(self.device["name"])
        name_lbl.setStyleSheet("color: #ddd; font-size: 12px;")
        name_lbl.setMinimumWidth(180)
        lay.addWidget(name_lbl, 1)

        cat_lbl = QLabel(self.device["category"])
        cat_lbl.setFixedWidth(72)
        cat_lbl.setStyleSheet(
            "color: #888; font-size: 10px; background: #2a2a2e; "
            "border-radius: 3px; padding: 1px 4px;"
        )
        lay.addWidget(cat_lbl)

        self.vol_slider = QSlider(Qt.Horizontal)
        self.vol_slider.setRange(0, 100)
        self.vol_slider.setValue(100)
        self.vol_slider.setFixedWidth(110)
        self.vol_slider.setEnabled(False)
        lay.addWidget(self.vol_slider)

        self.vol_label = QLabel("100%")
        self.vol_label.setFixedWidth(36)
        self.vol_label.setStyleSheet("color: #aaa; font-size: 11px;")
        lay.addWidget(self.vol_label)

        # wire up
        self.check.stateChanged.connect(self._on_check)
        self.vol_slider.valueChanged.connect(self._on_vol)

        self.setStyleSheet("""
            OutputDeviceRow {
                background: #18181c;
                border: 1px solid #2a2a2e;
                border-radius: 6px;
            }
            OutputDeviceRow:hover { border-color: #3a3a45; }
            QCheckBox::indicator { width:14px; height:14px; border-radius:3px;
                border:1px solid #555; background:#111; }
            QCheckBox::indicator:checked { background:#00c87a; border-color:#00c87a; }
            QSlider::groove:horizontal { height:4px; background:#2e2e38; border-radius:2px; }
            QSlider::handle:horizontal { width:12px; height:12px; margin:-4px 0;
                background:#00c87a; border-radius:6px; }
            QSlider::sub-page:horizontal { background:#00c87a; border-radius:2px; }
            QSlider::handle:horizontal:disabled { background:#444; }
        """)

    def _on_check(self, state):
        self.vol_slider.setEnabled(state == Qt.Checked)

    def _on_vol(self, val):
        self.vol_label.setText(f"{val}%")

    def is_selected(self):
        return self.check.isChecked()

    def get_volume(self):
        return self.vol_slider.value() / 100.0

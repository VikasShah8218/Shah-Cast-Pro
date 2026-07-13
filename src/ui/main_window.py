from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QPushButton, QSlider, QScrollArea,
    QGroupBox
)

from ..core.config import asset_path, LOGO_Main
from ..core.engine import AudioEngine
from ..core.utils import get_wasapi_devices, CATEGORY_ICON
from .widgets import VUMeter, OutputDeviceRow


class BroadcasterWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.engine = AudioEngine()
        self.output_rows: list[OutputDeviceRow] = []
        self.vu_timer = QTimer()
        self.vu_timer.timeout.connect(self._update_vu)
        self._build_ui()
        self._load_devices()

    # ── UI build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.logo_path = asset_path(LOGO_Main)
        self.setWindowTitle("Shah Cast Pro")
        self.setWindowIcon(QIcon(self.logo_path))
        self.setMinimumSize(620, 680)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #111114; color: #e0e0e0; }
            QGroupBox {
                border: 1px solid #2a2a2e; border-radius: 8px;
                margin-top: 14px; padding-top: 8px;
                font-size: 11px; color: #666;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }
            QComboBox {
                background: #1c1c20; border: 1px solid #333; border-radius: 6px;
                padding: 6px 10px; color: #ddd; font-size: 12px;
            }
            QComboBox::drop-down { border: none; width: 24px; }
            QComboBox QAbstractItemView {
                background: #1c1c20; border: 1px solid #333;
                selection-background-color: #00c87a22; color: #ddd;
            }
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical { background: #111; width: 6px; border-radius: 3px; }
            QScrollBar::handle:vertical { background: #333; border-radius: 3px; }
        """)

        root = QWidget()
        self.setCentralWidget(root)
        main = QVBoxLayout(root)
        main.setContentsMargins(20, 20, 20, 20)
        main.setSpacing(16)

        # ── Header
        hdr = QHBoxLayout()
        hdr.setSpacing(12)

        logo = QLabel()
        logo.setFixedSize(46, 46)
        logo.setAlignment(Qt.AlignCenter)
        logo_pixmap = QPixmap(self.logo_path)
        if not logo_pixmap.isNull():
            logo.setPixmap(logo_pixmap.scaled(
                38,
                38,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            ))
        else:
            logo.setText("SC")
        logo.setStyleSheet("""
            QLabel {
                border: 1px solid #2a2a2e;
                border-radius: 8px;
                color: #111114;
                font-size: 13px;
                font-weight: 700;
            }
        """)
        hdr.addWidget(logo)
        title = QLabel("Shah Cast Pro")
        title.setStyleSheet("font-size: 18px; font-weight: 600; color: #fff;")
        hdr.addWidget(title)
        hdr.addStretch()
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("font-size: 16px; color: #333;")
        self.status_label = QLabel("Stopped")
        self.status_label.setStyleSheet("font-size: 12px; color: #666;")
        hdr.addWidget(self.status_dot)
        hdr.addWidget(self.status_label)
        main.addLayout(hdr)

        # ── Input device
        in_group = QGroupBox("Input device (capture source)")
        in_lay = QVBoxLayout(in_group)
        in_lay.setSpacing(8)

        self.input_combo = QComboBox()
        in_lay.addWidget(self.input_combo)

        vu_row = QHBoxLayout()
        vu_lbl = QLabel("Level")
        vu_lbl.setStyleSheet("color: #666; font-size: 11px;")
        vu_row.addWidget(vu_lbl)
        self.vu = VUMeter()
        vu_row.addWidget(self.vu, 1)
        in_lay.addLayout(vu_row)
        main.addWidget(in_group)

        # ── Master volume
        mv_group = QGroupBox("Master volume")
        mv_lay = QHBoxLayout(mv_group)
        mv_lay.setSpacing(12)

        self.master_slider = QSlider(Qt.Horizontal)
        self.master_slider.setRange(0, 100)
        self.master_slider.setValue(100)
        self.master_slider.setStyleSheet("""
            QSlider::groove:horizontal { height:6px; background:#2e2e38; border-radius:3px; }
            QSlider::handle:horizontal { width:16px; height:16px; margin:-5px 0;
                background:#00c87a; border-radius:8px; }
            QSlider::sub-page:horizontal { background:#00c87a; border-radius:3px; }
        """)
        self.master_vol_label = QLabel("100%")
        self.master_vol_label.setFixedWidth(40)
        self.master_vol_label.setStyleSheet("color: #00c87a; font-size: 14px; font-weight: 600;")
        self.master_slider.valueChanged.connect(self._on_master_vol)
        mv_lay.addWidget(self.master_slider, 1)
        mv_lay.addWidget(self.master_vol_label)
        main.addWidget(mv_group)

        # ── Output devices
        out_group = QGroupBox("Output devices")
        out_lay = QVBoxLayout(out_group)
        out_lay.setSpacing(6)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedHeight(240)
        self.out_container = QWidget()
        self.out_container.setStyleSheet("background: transparent;")
        self.out_layout = QVBoxLayout(self.out_container)
        self.out_layout.setSpacing(4)
        self.out_layout.setContentsMargins(0, 0, 0, 0)
        self.out_layout.addStretch()
        scroll.setWidget(self.out_container)
        out_lay.addWidget(scroll)
        main.addWidget(out_group)

        # ── Broadcast button
        self.broadcast_btn = QPushButton("▶   Start Broadcasting")
        self.broadcast_btn.setFixedHeight(46)
        self.broadcast_btn.setStyleSheet("""
            QPushButton {
                background: #00c87a; color: #000; border: none;
                border-radius: 8px; font-size: 14px; font-weight: 700;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: #00e088; }
            QPushButton:pressed { background: #00a060; }
            QPushButton:disabled { background: #1e3a2a; color: #336644; }
        """)
        self.broadcast_btn.clicked.connect(self._toggle_broadcast)
        main.addWidget(self.broadcast_btn)

        # ── Footer info
        self.info_label = QLabel("Select an input device and at least one output to begin.")
        self.info_label.setStyleSheet("color: #555; font-size: 11px;")
        self.info_label.setAlignment(Qt.AlignCenter)
        main.addWidget(self.info_label)

    # ── Device loading ────────────────────────────────────────────────────────
    def _load_devices(self):
        inputs, outputs = get_wasapi_devices()
        self._inputs = inputs
        self._outputs = outputs

        self.input_combo.clear()
        for d in inputs:
            icon = CATEGORY_ICON.get(d["category"], "◆")
            self.input_combo.addItem(f"{icon}  {d['name']}  [{d['id']}]", d["id"])

        # Clear old rows
        for row in self.output_rows:
            self.out_layout.removeWidget(row)
            row.deleteLater()
        self.output_rows = []

        for d in outputs:
            row = OutputDeviceRow(d)
            self.output_rows.append(row)
            self.out_layout.insertWidget(self.out_layout.count() - 1, row)

    # ── Slots ─────────────────────────────────────────────────────────────────
    def _on_master_vol(self, val):
        self.master_vol_label.setText(f"{val}%")
        self.engine.master_volume = val / 100.0

    def _toggle_broadcast(self):
        if self.engine.running:
            self._stop()
        else:
            self._start()

    def _start(self):
        capture_id = self.input_combo.currentData()
        if capture_id is None:
            self.info_label.setText("⚠  No input device selected.")
            return

        selected = [(r.device["id"], r.get_volume())
                    for r in self.output_rows if r.is_selected()]
        if not selected:
            self.info_label.setText("⚠  Select at least one output device.")
            return

        output_ids = [oid for oid, _ in selected]
        device_volumes = {oid: vol for oid, vol in selected}

        self.engine.master_volume = self.master_slider.value() / 100.0

        try:
            self.engine.start(capture_id, output_ids, device_volumes)
        except Exception as ex:
            self.info_label.setText(f"⚠  Error: {ex}")
            return

        self.broadcast_btn.setText("■   Stop Broadcasting")
        self.broadcast_btn.setStyleSheet("""
            QPushButton {
                background: #c83030; color: #fff; border: none;
                border-radius: 8px; font-size: 14px; font-weight: 700;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: #e03a3a; }
            QPushButton:pressed { background: #a02020; }
        """)
        self.status_dot.setStyleSheet("font-size: 16px; color: #00c87a;")
        self.status_label.setStyleSheet("font-size: 12px; color: #00c87a;")
        self.status_label.setText("Broadcasting")
        cap_name = self.input_combo.currentText().split("[")[0].strip()
        out_names = [r.device["name"] for r in self.output_rows if r.is_selected()]
        self.info_label.setText(f"⟳  {cap_name}  →  {',  '.join(out_names)}")
        self.input_combo.setEnabled(False)
        self.vu_timer.start(50)   # 20fps VU update

    def _stop(self):
        self.vu_timer.stop()
        self.engine.stop()
        self.vu.set_level(0)
        self.broadcast_btn.setText("▶   Start Broadcasting")
        self.broadcast_btn.setStyleSheet("""
            QPushButton {
                background: #00c87a; color: #000; border: none;
                border-radius: 8px; font-size: 14px; font-weight: 700;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: #00e088; }
            QPushButton:pressed { background: #00a060; }
        """)
        self.status_dot.setStyleSheet("font-size: 16px; color: #333;")
        self.status_label.setStyleSheet("font-size: 12px; color: #666;")
        self.status_label.setText("Stopped")
        self.info_label.setText("Select an input device and at least one output to begin.")
        self.input_combo.setEnabled(True)

    def _update_vu(self):
        # Smooth decay
        target = self.engine.peak_level
        current = self.vu.level
        smoothed = current * 0.5 + target * 0.5
        self.vu.set_level(smoothed)

    def closeEvent(self, e):
        self.engine.stop()
        super().closeEvent(e)

import sys
from pathlib import Path

# ─── Audio constants ──────────────────────────────────────────────────────────
SAMPLE_RATE = 48000
CHANNELS    = 2
BLOCKSIZE   = 1024
DTYPE       = "float32"
QUEUE_SIZE  = 20
HOSTAPI     = 2   # WASAPI

# ─── App paths ────────────────────────────────────────────────────────────────
APP_DIR     = Path(__file__).resolve().parent.parent.parent
LOGO_Main   = "logo_02.png"
LOGO_FILE   = "logo_01.png"

def asset_path(file_name):
    """Return a path that works when run normally or from a PyInstaller bundle."""
    bundle_dir = Path(getattr(sys, "_MEIPASS", APP_DIR))
    bundled = bundle_dir / file_name
    if bundled.exists():
        return str(bundled)
    return str(APP_DIR / file_name)

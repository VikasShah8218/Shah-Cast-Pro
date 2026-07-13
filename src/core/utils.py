import sounddevice as sd
from .config import HOSTAPI

def categorise(name, max_in, max_out):
    n = name.lower()
    if "virtual" in n or "vac" in n or "cable" in n:
        return "Virtual"
    if "bluetooth" in n or "bthhfenum" in n or "headset" in n:
        return "Bluetooth"
    if "fxsound" in n or "nahimic" in n:
        return "DSP"
    if max_in > 0 and max_out == 0:
        return "Microphone"
    if max_out > 0 and max_in == 0:
        return "Speaker"
    return "Other"

CATEGORY_ICON = {
    "Virtual":    "⟳",
    "Bluetooth":  "⊛",
    "DSP":        "◈",
    "Microphone": "◎",
    "Speaker":    "◉",
    "Other":      "◆",
}

def get_wasapi_devices():
    devices = sd.query_devices()
    inputs, outputs = [], []
    for idx, d in enumerate(devices):
        if d["hostapi"] != HOSTAPI:
            continue
        cat = categorise(d["name"], d["max_input_channels"], d["max_output_channels"])
        entry = {"id": idx, "name": d["name"], "category": cat,
                 "rate": int(d["default_samplerate"]),
                 "in_ch": d["max_input_channels"], "out_ch": d["max_output_channels"]}
        if d["max_input_channels"] > 0:
            inputs.append(entry)
        if d["max_output_channels"] > 0:
            outputs.append(entry)
    return inputs, outputs

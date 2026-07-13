# Shah Cast Pro

![Shah Cast Pro Screenshot](Shah-Cast-Pro.png)

A professional PyQt-based audio broadcasting application. This app allows you to capture audio from an input device (WASAPI) and broadcast it to multiple output devices simultaneously with custom volume controls.

## Project Structure

- `main.py`: Entry point for the application.
- `src/core/`: Core audio processing logic and constants.
- `src/ui/`: User interface components and themes.
- `requirements.txt`: Python dependencies.

## Installation

### 1. Install Virtual Audio Cable Driver
For this application to function correctly as an audio broadcaster, you will need a virtual audio cable driver.
- Extract the `VBCABLE_Driver_Pack45.zip` file provided.
- Run the driver setup application (e.g., `VBCABLE_Setup_x64.exe` for 64-bit systems) as Administrator and complete the installation.
- Restart your computer if prompted.

### 2. Install Python Dependencies
Ensure you have Python installed, then install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application using:
```bash
python main.py
```

## Features
- Real-time VU meter for input monitoring.
- Simultaneous playback to multiple audio outputs.
- Individual volume control for each output.
- Clean and modern dark UI.

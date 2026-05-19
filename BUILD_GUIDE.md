# Build Guide

This project can be packaged into a standalone executable using `PyInstaller`.

## Prerequisites
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
pip install pyinstaller
```

## Building on Windows
Run the provided PyInstaller command:

```bash
pyinstaller --noconfirm --windowed --name FreeSpeechDesktop run.py
```

Or use the provided spec file if you need to bundle extra assets (like icon files if you add them later):

```bash
pyinstaller FreeSpeechDesktop.spec
```

### Important Notes
- `faster-whisper` and `ctranslate2` have binary dependencies. PyInstaller usually handles them, but if they fail to load, ensure you run the build on a clean environment.
- The resulting `.exe` will be in the `dist/FreeSpeechDesktop/` folder.
- **FFmpeg**: PyInstaller does NOT package `ffmpeg`. You still need to distribute `ffmpeg.exe` alongside your app or instruct users to install it.

## Building on macOS/Linux
The same command works:
```bash
pyinstaller --noconfirm --windowed --name FreeSpeechDesktop run.py
```
On macOS, this will create an `.app` bundle in `dist/`.

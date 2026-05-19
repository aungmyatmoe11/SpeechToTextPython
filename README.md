# FreeSpeech Desktop

FreeSpeech Desktop is a completely offline, free-to-use speech-to-text application powered by OpenAI's `faster-whisper`. 

It allows you to:
- Transcribe audio and video files offline.
- Record from your microphone and transcribe immediately.
- Download and transcribe public YouTube videos via `yt-dlp`.
- Export results to TXT, SRT, VTT, and JSON.

## Features
- Clean, responsive desktop UI built with PySide6.
- Background multithreading so the UI never freezes.
- Auto-detect languages or specify one manually.
- No paid API keys, no internet connection required after the initial model download.

## Requirements
- Python 3.11+
- `ffmpeg` installed on your system and available in PATH.

## Installation
See `USER_GUIDE.md` for detailed installation and usage instructions.

## Building
See `BUILD_GUIDE.md` to learn how to package this app into a standalone executable using PyInstaller.

## Privacy
All processing happens entirely locally on your machine. The app does not upload audio or text to any servers. The only network request made is to YouTube if you choose to use the YouTube transcription feature, which downloads the audio to your machine. Model files are downloaded from the Hugging Face hub on first use.

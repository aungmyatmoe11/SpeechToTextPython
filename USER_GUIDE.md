# User Guide

## Installation

### Step 1: Install Python
Ensure Python 3.11 or higher is installed. 

### Step 2: Install FFmpeg (Crucial)
This app uses `ffmpeg` to convert audio formats. You **must** install it and add it to your system PATH.
- **Windows**: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/), extract it, and add the `bin` folder to your Environment Variables `PATH`.
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt install ffmpeg`

### Step 3: Install Dependencies
Open a terminal in the project directory and run:
```bash
pip install -r requirements.txt
```

### Step 4: Run the App
```bash
python run.py
```

## How to Use Features

### Transcribe File
1. Click **File** on the sidebar.
2. Click **Browse** and select an audio/video file.
3. Select the desired Model and Language.
4. Click **Start Transcription**.
5. Once complete, you can copy the text or export to TXT, SRT, VTT, or JSON.

### Record Microphone
1. Click **Microphone** on the sidebar.
2. Click **Start Recording**, speak into your mic, then click **Stop Recording**.
3. Click **Transcribe Recording**.

### Transcribe YouTube
1. Click **YouTube** on the sidebar.
2. Paste a valid YouTube URL.
3. Click **Download Audio**.
4. Once downloaded, click **Transcribe Downloaded Audio**.

## Choosing a Model
The first time you transcribe, the app downloads the model files (usually to your user cache directory like `~/.cache/huggingface/hub/`).
- **tiny / base**: Fastest, lower accuracy. Good for quick tests.
- **small**: Recommended balance.
- **medium / large**: Highly accurate, requires more memory and time.

## Common Errors
- **ffmpeg not found**: You didn't install ffmpeg or it's not in your PATH. Follow Step 2.
- **Out of memory**: You selected a model too large for your system. Try `small` or `base`.
- **Model download failed**: Ensure you have an internet connection the *first time* you run a specific model size.

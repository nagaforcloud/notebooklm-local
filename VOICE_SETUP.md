# Voice Input/Output Setup Instructions

## Overview
NotebookLM supports fully offline voice input and output using:
- **Speech-to-Text**: Whisper.cpp with tiny.en model
- **Text-to-Speech**: Piper with en_US-lessac-low voice

## Automatic Setup
The application will automatically download the required models on first use:
- Whisper model: `models/whisper-tiny.en.bin` (~75MB)
- Piper model: `models/piper-us-lessac-low.onnx` (~60MB)
- Piper config: `models/piper-us-lessac-low.onnx.json` (~5KB)

## Manual Setup (if automatic download fails)

### 1. Download Whisper Model
```bash
cd /path/to/notebooklm/models
curl -L https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.en.bin -o whisper-tiny.en.bin
```

### 2. Download Piper Voice Model
```bash
cd /path/to/notebooklm/models
curl -L https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/low/en_US-lessac-low.onnx -o piper-us-lessac-low.onnx
curl -L https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/low/en_US-lessac-low.onnx.json -o piper-us-lessac-low.onnx.json
```

## System Requirements
- **macOS**: Built-in `say` and `afplay` commands
- **Linux**: Install `sox` for recording and `aplay` for playback
- **Windows**: Not fully supported (fallback to pyttsx3)

## Troubleshooting

### Whisper Model Issues
If Whisper model fails to load:
1. Ensure you have the correct model file
2. Try reinstalling whispercpp: `pip install --force-reinstall whispercpp`

### Audio Recording Issues
If recording fails:
1. Install sox: `brew install sox` (macOS) or `sudo apt-get install sox` (Linux)
2. Ensure microphone permissions are granted

### Audio Playback Issues
If playback fails:
1. Check that `afplay` (macOS) or `aplay` (Linux) is available
2. Install audio playback tools if missing

## Memory Usage
The voice models are designed to be lightweight:
- Whisper tiny.en: ~75MB RAM
- Piper voice: ~60MB RAM
- Total additional RAM usage: <200MB (well under the 2GB limit)

## Usage Tips
1. Speak clearly and at a moderate pace for best transcription results
2. Use the "🎤 Speak Question" button in the summary or chat sections
3. Use the "🔊 Listen to Answer" button to hear document summaries
4. The system will automatically fallback to system tools if models aren't available
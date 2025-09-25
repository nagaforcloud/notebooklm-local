# 🛠️ NotebookLM Setup Automation

Automated setup system for NotebookLM-Local with idempotent design and comprehensive error handling.

## 📋 Overview

The setup automation system ensures all dependencies are properly installed and configured for optimal NotebookLM performance:

- **System Checks**: Verifies macOS (Apple Silicon) with sufficient RAM
- **Python Packages**: Installs all required dependencies from `requirements.txt`
- **Model Downloads**: Retrieves LLM, TTS, and STT models automatically
- **Metal Support**: Verifies Apple Silicon acceleration for llama.cpp
- **Idempotent**: Safe to re-run multiple times without side effects

## 🚀 Quick Start

### Automated Setup (Recommended)
```bash
# From project root directory
./scripts/setup_notebooklm.sh
```

This script will:
1. Create a virtual environment
2. Install all Python dependencies
3. Download required models
4. Verify system compatibility
5. Provide detailed status updates

### Manual Setup
```bash
# From project root directory
python scripts/setup.py
```

## 📁 Directory Structure

```
notebooklm-local/
├── scripts/
│   ├── setup.py              # Python setup automation
│   ├── setup_notebooklm.sh   # Shell setup script
│   └── verify_requirements.py # Dependency verification
├── models/                   # Downloaded models (auto-created)
├── notebooks/                # User notebooks (auto-created)
├── uploads/                  # Temporary file storage (auto-created)
└── ...
```

## 🧰 System Requirements

### Minimum Requirements
- **OS**: macOS 12+ (Apple Silicon M1/M2/M3 recommended)
- **RAM**: 16GB+ (32GB recommended for optimal performance)
- **Storage**: 5GB+ free space for models and dependencies
- **Python**: 3.9+

### Recommended Specifications
- **OS**: macOS 13+ (Ventura or later)
- **CPU**: Apple M2/M3 chip
- **RAM**: 32GB
- **Storage**: 10GB+ free space

## 📦 Dependencies Installed

### Core Inference
- `llama-cpp-python[metal]==0.3.16` - Local LLM inference with Metal acceleration
- `sentence-transformers>=2.5.1` - Lightweight embedding generation
- `torch>=2.6.0` - Required by sentence-transformers
- `transformers>=4.40.0` - Hugging Face transformers

### Document Processing
- `pymupdf==1.24.11` - PDF parsing (fast & efficient on M1)
- `python-docx==0.8.11` - DOCX file support

### Audio Processing
- `SpeechRecognition>=3.10.0` - Speech-to-text
- `pyttsx3==2.90` - Text-to-speech (fallback)
- `pyaudio>=0.2.11` - Audio recording
- `whispercpp>=0.0.17` - Offline speech-to-text
- `piper-tts>=1.3.0` - Offline text-to-speech

### UI & Utilities
- `streamlit>=1.32.2` - Web interface
- `tqdm>=4.66.4` - Progress bars
- `numpy>=1.26.4` - Array operations
- `pydantic>=2.7.1` - Data validation
- `scikit-learn>=1.3.0` - Machine learning
- `nltk>=3.8.1` - Natural language processing

## 🤖 Models Downloaded

### Primary LLM
- **Model**: Qwen3-4B-Instruct-2507-Q4_K_M.gguf
- **Size**: ~2.4GB
- **Source**: Hugging Face
- **Path**: `models/Qwen3-4B-Instruct-2507-Q4_K_M.gguf`

### Text-to-Speech (TTS)
- **Model**: en_US-lessac-low.onnx
- **Size**: ~60MB
- **Source**: Piper TTS
- **Path**: `models/en_US-lessac-low.onnx`

### Speech-to-Text (STT)
- **Model**: ggml-tiny.en.bin
- **Size**: ~75MB
- **Source**: Whisper.cpp
- **Path**: `models/ggml-tiny.en.bin`

## 🔧 Idempotent Design

The setup automation is designed to be safely re-run multiple times:

- **Directory Creation**: Uses `exist_ok=True` to avoid errors
- **File Downloads**: Checks existing files before downloading
- **Package Installation**: Uses `pip install` which handles upgrades
- **Model Verification**: Validates file integrity before use

### Safe Re-run Behavior
1. Skips existing directories
2. Verifies existing files before replacement
3. Updates outdated packages
4. Preserves user data and configurations

## 🎯 Verification Process

After setup, verify all components work correctly:

```bash
# From project root directory
python scripts/verify_requirements.py
```

This script checks:
- ✅ Python version (3.9+)
- ✅ Package installations
- ✅ Model availability
- ✅ Metal support
- ✅ Audio tools
- ✅ System compatibility

## 🛠️ Troubleshooting

### Common Issues

#### 1. Model Download Failures
```bash
# Manually download models
cd models/
wget https://huggingface.co/...
```

#### 2. Metal Support Issues
```bash
# Reinstall with Metal support
CMAKE_ARGS="-DLLAMA_METAL=on" pip install llama-cpp-python --force-reinstall --no-cache-dir
```

#### 3. Audio Tool Problems
```bash
# Install system audio dependencies
brew install portaudio
pip install pyaudio
```

#### 4. Permission Errors
```bash
# Fix file permissions
chmod +x scripts/*.sh
chown -R $(whoami) .
```

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| "Model not found" | Missing model files | Run setup again |
| "Metal not supported" | Non-Apple Silicon system | Use CPU inference |
| "Package installation failed" | Network or permission issues | Check internet connection, run with sudo |
| "Audio tools not available" | Missing system dependencies | Install PortAudio |

## 🔄 Updating Dependencies

To update to the latest versions:

```bash
# Update Python packages
pip install --upgrade -r requirements.txt

# Re-run setup to verify
python scripts/setup.py
```

## 🧪 Development Workflow

For developers working on the setup automation:

1. **Modify setup.py**: Update installation logic or add new dependencies
2. **Test idempotency**: Run setup multiple times to verify safety
3. **Update documentation**: Keep this file current with changes
4. **Verify cross-platform**: Test on different macOS versions

## 📈 Performance Optimization

### Apple Silicon Acceleration
The setup automatically configures Metal acceleration for:
- **LLM Inference**: llama.cpp with GPU offloading
- **Embedding Generation**: Accelerated matrix operations
- **Audio Processing**: Hardware-accelerated signal processing

### Memory Management
- Models loaded with optimal context windows (8k tokens)
- GPU layers offloaded via Metal (1 layer recommended)
- Thread count optimized for M-series chips (4 threads)

## 🔒 Privacy & Security

### Local Processing
- All models downloaded to local `models/` directory
- No network calls during normal operation
- User data never leaves the device

### Secure Installation
- Packages installed in virtual environment
- Models verified before use
- No external tracking or telemetry

## 🆘 Support

If you encounter issues:

1. **Check logs**: Look in `logs/` directory for detailed error messages
2. **Run verification**: `python scripts/verify_requirements.py`
3. **Review documentation**: This file and `README.md`
4. **Report issues**: Open GitHub issue with error details

### Diagnostic Information to Include
- macOS version and chip type
- Python version
- Error messages from terminal
- Output of verification script
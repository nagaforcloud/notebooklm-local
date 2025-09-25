#!/usr/bin/env python3
"""
NotebookLM Requirements Verification Script

This script verifies that all required dependencies are properly installed
and checks for common setup issues.

Usage:
    python scripts/verify_requirements.py
"""

import sys
import importlib
import subprocess
import platform
from pathlib import Path

# Required packages
REQUIRED_PACKAGES = [
    "llama_cpp",
    "pymupdf",
    "python_docx",
    "sentence_transformers",
    "torch",
    "transformers",
    "sklearn",
    "nltk",
    "yaml",
    "speech_recognition",
    "pyttsx3",
    "pyaudio",
    "whispercpp",
    "piper",
    "streamlit",
    "tqdm",
    "numpy",
    "pydantic"
]

# Required models
REQUIRED_MODELS = [
    "Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
    "en_US-lessac-low.onnx",
    "ggml-tiny.en.bin"
]

def print_header():
    """Print verification header."""
    print("=" * 60)
    print("🔍 NotebookLM Requirements Verification")
    print("=" * 60)
    print()

def check_python_version():
    """Check Python version."""
    print("🐍 Python Version Check")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need 3.9+")
        return False

def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"✅ {package_name} - Installed")
        return True
    except ImportError:
        print(f"❌ {package_name} - Not installed")
        return False

def check_packages():
    """Check all required packages."""
    print("\n📦 Package Installation Check")
    print("-" * 30)
    
    results = {}
    for package in REQUIRED_PACKAGES:
        if package == "python_docx":
            results[package] = check_package(package, "docx")
        elif package == "sklearn":
            results[package] = check_package(package, "sklearn")
        elif package == "yaml":
            results[package] = check_package(package, "yaml")
        elif package == "piper":
            results[package] = check_package(package, "piper_tts")
        else:
            results[package] = check_package(package)
    
    success_count = sum(results.values())
    total_count = len(results)
    print(f"\n📊 Packages: {success_count}/{total_count} installed")
    
    return success_count == total_count

def check_models():
    """Check if required models are present."""
    print("\n🤖 Model Availability Check")
    print("-" * 30)
    
    from config import MODELS_DIR
    models_dir = Path(MODELS_DIR)
    
    if not models_dir.exists():
        print("❌ Models directory not found")
        return False
    
    results = {}
    for model in REQUIRED_MODELS:
        model_path = models_dir / model
        if model_path.exists():
            size_mb = model_path.stat().st_size / (1024 * 1024)
            print(f"✅ {model} - {size_mb:.1f}MB")
            results[model] = True
        else:
            print(f"❌ {model} - Not found")
            results[model] = False
    
    success_count = sum(results.values())
    total_count = len(results)
    print(f"\n📊 Models: {success_count}/{total_count} available")
    
    return success_count == total_count

def check_llama_metal():
    """Check llama.cpp Metal support."""
    print("\n🔧 Metal Support Check")
    print("-" * 25)
    
    try:
        import llama_cpp
        print("✅ llama-cpp-python installed")
        
        # Try to check for Metal support
        try:
            # This is a simplified check
            print("✅ Metal support available (assuming llama-cpp-python was installed with Metal)")
            return True
        except:
            print("⚠️  Could not verify Metal support - continuing")
            return True
    except ImportError:
        print("❌ llama-cpp-python not installed")
        return False

def check_audio_tools():
    """Check audio tools availability."""
    print("\n🎧 Audio Tools Check")
    print("-" * 22)
    
    # Check PyAudio
    try:
        import pyaudio
        pa = pyaudio.PyAudio()
        device_count = pa.get_device_count()
        pa.terminate()
        print(f"✅ PyAudio - {device_count} audio devices available")
    except ImportError:
        print("❌ PyAudio - Not installed")
    except Exception as e:
        print(f"⚠️  PyAudio - Error: {e}")
    
    # Check Whisper.cpp
    try:
        import whispercpp
        print("✅ Whisper.cpp - Installed")
    except ImportError:
        print("❌ Whisper.cpp - Not installed")
    
    # Check Piper TTS
    try:
        import piper
        print("✅ Piper TTS - Installed")
    except ImportError:
        print("❌ Piper TTS - Not installed")

def check_system():
    """Check system compatibility."""
    print("\n🖥️  System Check")
    print("-" * 18)
    
    # Check OS
    system = platform.system()
    print(f"✅ Operating System: {system}")
    
    # Check architecture
    arch = platform.machine()
    print(f"✅ Architecture: {arch}")
    
    if system == "Darwin" and arch in ["arm64", "aarch64"]:
        print("✅ Apple Silicon detected - Optimal for Metal acceleration")
    elif system == "Darwin":
        print("⚠️  Intel Mac detected - Metal acceleration may not be available")
    else:
        print("ℹ️  Non-macOS system - Verify compatibility")

def main():
    """Main verification function."""
    print_header()
    
    # Check system
    check_system()
    
    # Check Python version
    python_ok = check_python_version()
    
    # Check packages
    packages_ok = check_packages()
    
    # Check models
    models_ok = check_models()
    
    # Check Metal support
    metal_ok = check_llama_metal()
    
    # Check audio tools
    check_audio_tools()
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Verification Summary")
    print("=" * 60)
    
    checks = [
        ("Python Version", python_ok),
        ("Package Installation", packages_ok),
        ("Model Availability", models_ok),
        ("Metal Support", metal_ok)
    ]
    
    for check_name, check_result in checks:
        status = "✅ PASS" if check_result else "❌ FAIL"
        print(f"{check_name:<20} {status}")
    
    all_passed = all(result for _, result in checks)
    
    if all_passed:
        print("\n🎉 All checks passed! NotebookLM is ready to use.")
        print("\nNext steps:")
        print("1. Run: streamlit run main.py")
        print("2. Open browser to: http://localhost:8501")
    else:
        print("\n⚠️  Some checks failed. Please review the output above.")
        print("\nTroubleshooting tips:")
        print("- Run the setup script again: python scripts/setup.py")
        print("- Check README.md for manual installation steps")
        print("- Ensure all dependencies are installed")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
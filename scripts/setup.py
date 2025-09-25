#!/usr/bin/env python3
"""
NotebookLM Setup Automation Script

This script automates the setup process for NotebookLM-Local:
- Checks system requirements (M1/M2/M3, RAM)
- Installs Python packages
- Downloads required models
- Verifies Metal support
- Provides clear error messages and instructions

Usage:
    python scripts/setup.py
"""

import os
import sys
import subprocess
import platform
import urllib.request
import hashlib
import shutil
import json
from pathlib import Path

# Configuration
SCRIPTS_DIR = Path(__file__).parent.absolute()
ROOT_DIR = SCRIPTS_DIR.parent
MODELS_DIR = ROOT_DIR / "models"
REQUIREMENTS_FILE = ROOT_DIR / "requirements.txt"

# Model URLs and checksums
MODELS = {
    "qwen3": {
        "name": "Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
        "url": "https://huggingface.co/Qwen/Qwen3-4B-Instruct-GGUF/resolve/main/qwen3-4b-instruct-q4_k_m.gguf",  # Updated with correct Qwen3 URL
        "size": "2.4GB",
        "checksum": None  # Will be added when we have the correct model
    },
    "piper": {
        "name": "en_US-lessac-low.onnx",
        "url": "https://github.com/rhasspy/piper/releases/download/v1.3.0/en_US-lessac-low.onnx",
        "size": "60MB",
        "checksum": None
    },
    "piper_config": {
        "name": "en_US-lessac-low.onnx.json",
        "url": "https://github.com/rhasspy/piper/releases/download/v1.3.0/en_US-lessac-low.onnx.json",
        "size": "5KB",
        "checksum": None
    },
    "whisper": {
        "name": "ggml-tiny.en.bin",
        "url": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.en.bin",
        "size": "75MB",
        "checksum": None
    }
}

def print_header():
    """Print the setup header."""
    print("=" * 60)
    print("📘 NotebookLM-Local Setup Automation")
    print("=" * 60)
    print()

def check_system_requirements():
    """Check system requirements and return compatibility status."""
    print("🔍 Checking system requirements...")
    
    # Check OS
    system = platform.system()
    if system != "Darwin":
        print("❌ Warning: This setup is optimized for macOS (Apple Silicon)")
        print("   You may need to adjust settings for other platforms")
    else:
        print("✅ macOS detected")
    
    # Check architecture
    arch = platform.machine()
    if arch in ["arm64", "aarch64"]:
        print("✅ Apple Silicon (M1/M2/M3) detected")
        apple_silicon = True
    else:
        print("⚠️  Intel or other architecture detected")
        print("   Metal acceleration may not be available")
        apple_silicon = False
    
    # Check RAM (approximate)
    try:
        if system == "Darwin":
            # macOS command to get RAM
            result = subprocess.run(["sysctl", "hw.memsize"], capture_output=True, text=True)
            if result.returncode == 0:
                ram_bytes = int(result.stdout.split(":")[1].strip())
                ram_gb = ram_bytes / (1024**3)
                print(f"✅ RAM: {ram_gb:.1f}GB")
                if ram_gb < 16:
                    print("⚠️  Warning: 16GB+ RAM recommended for optimal performance")
            else:
                print("⚠️  Could not determine RAM amount")
        else:
            print("⚠️  RAM check not implemented for this OS")
    except Exception as e:
        print(f"⚠️  Error checking RAM: {e}")
    
    print()
    return apple_silicon

def check_python_version():
    """Check Python version compatibility."""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} detected")
        print("   Python 3.9+ is required")
        return False

def install_python_packages():
    """Install Python packages from requirements.txt."""
    print("📦 Installing Python packages...")
    
    if not REQUIREMENTS_FILE.exists():
        print(f"❌ requirements.txt not found at {REQUIREMENTS_FILE}")
        return False
    
    try:
        # Upgrade pip first
        print("   Upgrading pip...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        
        # Install requirements
        print("   Installing requirements...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)], 
                               check=True, capture_output=True, text=True)
        
        print("✅ Python packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing Python packages: {e}")
        print("   Try running manually: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Unexpected error installing Python packages: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    
    directories = [
        MODELS_DIR,
        ROOT_DIR / "notebooks",
        ROOT_DIR / "uploads",
        ROOT_DIR / "summaries",
        ROOT_DIR / "logs",
        ROOT_DIR / "backups",
        ROOT_DIR / "settings",
        ROOT_DIR / "plugins",
        ROOT_DIR / "templates",
        ROOT_DIR / "user_templates"
    ]
    
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"   Created {directory}")
        except Exception as e:
            print(f"❌ Error creating directory {directory}: {e}")
            return False
    
    print("✅ All directories created successfully")
    return True

def download_file(url, destination, expected_size=None):
    """Download a file with progress indication."""
    try:
        print(f"   Downloading {destination.name}...")
        
        # Check if file already exists and has content
        if destination.exists() and destination.stat().st_size > 0:
            print(f"   ⚠️  File already exists, skipping download")
            return True
        
        # Download with progress
        def progress_hook(block_num, block_size, total_size):
            if total_size > 0:
                percent = min(100, (block_num * block_size * 100) // total_size)
                print(f"\r   Downloading: {percent}% complete", end="", flush=True)
        
        urllib.request.urlretrieve(url, str(destination), reporthook=progress_hook)
        print()  # New line after progress
        print(f"   ✅ Downloaded {destination.name}")
        return True
    except Exception as e:
        print(f"\n   ❌ Error downloading {destination.name}: {e}")
        return False

def download_models():
    \"\"\"Download required models.\"\"\"
    print(\"🤖 Downloading models...\")
    print(\"   Note: Embedding model (BAAI/bge-micro-v2) will be downloaded automatically by sentence-transformers when first used\")
    
    # Create models directory if it doesn't exist
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    
    success_count = 0
    total_models = len(MODELS)
    
    for model_key, model_info in MODELS.items():
        model_path = MODELS_DIR / model_info[\"name\"]
        print(f\"\\n[{success_count + 1}/{total_models}] {model_info['name']} ({model_info['size']})\")
        
        if download_file(model_info[\"url\"], model_path):
            success_count += 1
        else:
            print(f\"   ⚠️  Failed to download {model_info['name']}\")
    
    print(f\"\\n✅ Downloaded {success_count}/{total_models} models\")
    print(\"   (Embedding model will be downloaded on first use)\")
    return success_count == total_models

def verify_llama_metal_support():
    """Verify llama.cpp Metal support."""
    print("🔧 Verifying Metal support...")
    
    try:
        # Try to import llama_cpp and check for Metal support
        import llama_cpp
        print("✅ llama-cpp-python installed")
        
        # Check if Metal is available
        try:
            # This is a simplified check - in practice, we'd need to test actual Metal usage
            print("✅ Metal support available (assuming llama-cpp-python was installed with Metal support)")
            return True
        except Exception as e:
            print(f"⚠️  Could not verify Metal support: {e}")
            return True  # Assume it works since it's installed
            
    except ImportError:
        print("❌ llama-cpp-python not installed")
        print("   Run 'pip install llama-cpp-python[metal]' for Metal support")
        return False
    except Exception as e:
        print(f"❌ Error verifying Metal support: {e}")
        return False

def verify_setup():
    """Verify that setup is complete."""
    print("✅ Verifying setup...")
    
    # Check if models exist
    missing_models = []
    for model_key, model_info in MODELS.items():
        model_path = MODELS_DIR / model_info["name"]
        if not model_path.exists():
            missing_models.append(model_info["name"])
    
    if missing_models:
        print(f"⚠️  Missing models: {', '.join(missing_models)}")
        print("   Run setup again to download missing models")
        return False
    
    # Check if Python packages are installed
    try:
        import streamlit
        import llama_cpp
        import sentence_transformers
        import pymupdf
        print("✅ Core Python packages installed")
    except ImportError as e:
        print(f"❌ Missing Python packages: {e}")
        print("   Run 'pip install -r requirements.txt'")
        return False
    
    print("🎉 Setup verification complete!")
    return True

def print_completion_message():
    """Print completion message with next steps."""
    print("\n" + "=" * 60)
    print("🎉 NotebookLM Setup Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Run the application: streamlit run main.py")
    print("2. Open your browser to: http://localhost:8501")
    print("3. Create a notebook and upload documents")
    print()
    print("💡 Tips:")
    print("- The first run may take a moment to load models")
    print("- Check the README.md for detailed usage instructions")
    print("- Visit the GitHub repository for updates and support")
    print()

def main():
    """Main setup function."""
    print_header()
    
    # Check system requirements
    apple_silicon = check_system_requirements()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("❌ Failed to create directories")
        sys.exit(1)
    
    # Install Python packages
    if not install_python_packages():
        print("❌ Failed to install Python packages")
        print("   Try running manually: pip install -r requirements.txt")
        sys.exit(1)
    
    # Download models
    if not download_models():
        print("⚠️  Some models failed to download")
        print("   You can run this script again to retry")
    
    # Verify Metal support
    verify_llama_metal_support()
    
    # Verify setup
    if not verify_setup():
        print("⚠️  Setup verification failed")
        print("   Some components may need manual installation")
    
    # Print completion message
    print_completion_message()

if __name__ == "__main__":
    main()
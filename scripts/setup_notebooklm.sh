#!/bin/bash

# setup_notebooklm.sh - Setup script for NotebookLM-Local
# Usage: ./setup_notebooklm.sh

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[STATUS]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -f "main.py" ] || [ ! -f "requirements.txt" ] || [ ! -d "src" ]; then
    print_error "This script must be run from the NotebookLM-Local project root directory."
    print_error "Please navigate to the project root and run: ./scripts/setup_notebooklm.sh"
    exit 1
fi

print_status "Starting NotebookLM-Local setup..."

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
print_status "Python version: $PYTHON_VERSION"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# Install requirements
print_status "Installing Python requirements..."
pip install -r requirements.txt
print_success "Python requirements installed"

# Create directories
print_status "Creating directories..."
mkdir -p models notebooks uploads summaries logs backups settings plugins templates user_templates
print_success "Directories created"

# Run Python setup script
print_status "Running Python setup automation..."
python scripts/setup.py
print_success "Python setup completed"

# Check for Metal support
print_status "Checking Metal support..."
if python -c "import llama_cpp; print('llama-cpp-python with Metal support installed')" 2>/dev/null; then
    print_success "Metal support available"
else
    print_warning "Metal support not detected. Installing llama-cpp-python with Metal support..."
    pip uninstall -y llama-cpp-python
    CMAKE_ARGS="-DLLAMA_METAL=on" pip install llama-cpp-python --no-cache-dir
    if python -c "import llama_cpp; print('llama-cpp-python with Metal support installed')" 2>/dev/null; then
        print_success "Metal support installed"
    else
        print_warning "Failed to install Metal support. Continuing without it."
    fi
fi

print_success "NotebookLM-Local setup completed!"

echo ""
echo "Next steps:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Run the application: streamlit run main.py"
echo "3. Open your browser to: http://localhost:8501"
echo ""
echo "For detailed instructions, see README.md"
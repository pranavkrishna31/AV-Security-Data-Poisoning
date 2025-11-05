#!/bin/bash
# AV-Security-Data-Poisoning Setup Script for Mac/Linux
# 100% Free, CPU-Only, No GPU Required

set -e  # Exit on error

echo "========================================"
echo "AV Security Data Poisoning Setup"
echo "100% Free - CPU-Only - Cross-Platform"
echo "========================================"
echo ""

# Detect OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
else
    OS="Linux"
fi
echo "Detected OS: $OS"
echo ""

# Check Python installation
echo "[1/7] Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    PIP_CMD=pip3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
    PIP_CMD=pip
else
    echo "ERROR: Python not found!"
    echo "Please install Python 3.9+ from https://www.python.org/downloads/"
    if [[ "$OS" == "Linux" ]]; then
        echo "Or run: sudo apt install python3.9 python3-pip  # Debian/Ubuntu"
        echo "Or run: sudo yum install python39 python3-pip    # CentOS/RHEL"
    elif [[ "$OS" == "macOS" ]]; then
        echo "Or run: brew install python@3.9  # If you have Homebrew"
    fi
    exit 1
fi

$PYTHON_CMD --version
echo "OK: Python found!"
echo ""

# Check pip
echo "[2/7] Checking pip..."
if ! $PIP_CMD --version &> /dev/null; then
    echo "ERROR: pip not found!"
    echo "Installing pip..."
    $PYTHON_CMD -m ensurepip --default-pip
fi
echo "OK: pip found!"
echo ""

# Create virtual environment
echo "[3/7] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists, skipping..."
else
    $PYTHON_CMD -m venv venv
    echo "OK: Virtual environment created!"
fi
echo ""

# Activate virtual environment
echo "[4/7] Activating virtual environment..."
source venv/bin/activate
echo "OK: Virtual environment activated!"
echo ""

# Upgrade pip
echo "[5/7] Upgrading pip..."
pip install --upgrade pip setuptools wheel
echo "OK: pip upgraded!"
echo ""

# Install PyTorch CPU
echo "[6/7] Installing PyTorch (CPU version)..."
echo "This may take a few minutes..."

if [[ "$OS" == "macOS" ]] && [[ $(uname -m) == "arm64" ]]; then
    echo "Detected Apple Silicon (M1/M2), installing optimized PyTorch..."
    pip install torch torchvision torchaudio
else
    echo "Installing CPU-only PyTorch..."
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
fi
echo "OK: PyTorch installed!"
echo ""

# Install other dependencies
echo "[7/7] Installing other dependencies..."
pip install -r docker/requirements-cpu.txt
echo "OK: All dependencies installed!"
echo ""

# Verify installation
echo "========================================"
echo "Verifying installation..."
echo "========================================"
python -c "import torch; print('PyTorch version:', torch.__version__); print('Device:', 'GPU' if torch.cuda.is_available() else 'CPU (Perfect!)')"
python -c "import numpy; print('NumPy version:', numpy.__version__)"
python -c "import cv2; print('OpenCV version:', cv2.__version__)"
echo ""

# Additional macOS message
if [[ "$OS" == "macOS" ]] && [[ $(uname -m) == "arm64" ]]; then
    echo "Note: You're on Apple Silicon!"
    echo "PyTorch will use Metal Performance Shaders (MPS) for acceleration."
    echo "This is faster than CPU-only but still free and doesn't require a dedicated GPU!"
    echo ""
fi

echo "========================================"
echo "SUCCESS! Setup complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Your virtual environment is activated"
echo "2. Run: python scripts/data/download_kitti.py --subset"
echo "3. Run: python scripts/training/train_detector.py"
echo ""
echo "To activate the environment later, run:"
echo "   source venv/bin/activate"
echo ""
echo "For help, see docs/FREE-SETUP-GUIDE.md"
echo "========================================"

@echo off
REM AV-Security-Data-Poisoning Setup Script for Windows
REM 100% Free, CPU-Only, No GPU Required

echo ========================================
echo AV Security Data Poisoning Setup
echo 100%% Free - CPU-Only - Cross-Platform
echo ========================================
echo.

REM Check Python installation
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.9+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)
python --version
echo OK: Python found!
echo.

REM Check pip
echo [2/6] Checking pip...
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip not found!
    echo Installing pip...
    python -m ensurepip --default-pip
)
echo OK: pip found!
echo.

REM Create virtual environment
echo [3/6] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists, skipping...
) else (
    python -m venv venv
    echo OK: Virtual environment created!
)
echo.

REM Activate virtual environment
echo [4/6] Activating virtual environment...
call venv\Scripts\activate.bat
echo OK: Virtual environment activated!
echo.

REM Upgrade pip
echo [5/6] Upgrading pip...
python -m pip install --upgrade pip setuptools wheel
echo OK: pip upgraded!
echo.

REM Install PyTorch CPU
echo [6/6] Installing PyTorch (CPU version)...
echo This may take a few minutes...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
echo OK: PyTorch CPU installed!
echo.

REM Install other dependencies
echo [7/7] Installing other dependencies...
pip install -r docker/requirements-cpu.txt
echo OK: All dependencies installed!
echo.

REM Verify installation
echo ========================================
echo Verifying installation...
echo ========================================
python -c "import torch; print('PyTorch version:', torch.__version__); print('Device:', 'GPU' if torch.cuda.is_available() else 'CPU (Perfect!)')"
python -c "import numpy; print('NumPy version:', numpy.__version__)"
python -c "import cv2; print('OpenCV version:', cv2.__version__)"
echo.

echo ========================================
echo SUCCESS! Setup complete!
echo ========================================
echo.
echo Next steps:
echo 1. Your virtual environment is activated
echo 2. Run: python scripts/data/download_kitti.py --subset
echo 3. Run: python scripts/training/train_detector.py
echo.
echo To activate the environment later, run:
echo    venv\Scripts\activate
echo.
echo For help, see docs/FREE-SETUP-GUIDE.md
echo ========================================

pause

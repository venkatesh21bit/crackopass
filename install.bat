@echo off
REM Installation Script for AI Password Cracking System
REM Run this script to install all dependencies

echo ============================================================
echo AI-Powered Password Cracking System - Installation
echo ============================================================
echo.

REM Check if Python is installed
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

python --version
echo OK: Python is installed
echo.

REM Check if pip is installed
echo [2/5] Checking pip installation...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip is not installed
    echo Please install pip or reinstall Python with pip included
    pause
    exit /b 1
)

pip --version
echo OK: pip is installed
echo.

REM Upgrade pip
echo [3/5] Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install PyTorch (check for GPU)
echo [4/5] Installing PyTorch...
echo.
echo Choose installation type:
echo 1. GPU (NVIDIA CUDA 11.8) - Recommended if you have NVIDIA GPU
echo 2. CPU only - Works on any computer but slower
echo.
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo Installing PyTorch with GPU support...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else if "%choice%"=="2" (
    echo Installing PyTorch CPU version...
    pip install torch torchvision torchaudio
) else (
    echo Invalid choice. Installing CPU version...
    pip install torch torchvision torchaudio
)
echo.

REM Install other dependencies
echo [5/5] Installing other dependencies...
pip install -r requirements.txt
echo.

REM Verify installation
echo ============================================================
echo Verifying installation...
echo ============================================================
echo.

python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available())"
if %errorlevel% neq 0 (
    echo WARNING: PyTorch verification failed
) else (
    echo OK: PyTorch installed successfully
)
echo.

python -c "import numpy; import pandas; import sklearn; print('Scientific libraries: OK')"
if %errorlevel% neq 0 (
    echo WARNING: Some scientific libraries may be missing
) else (
    echo OK: Scientific libraries installed
)
echo.

python -c "import pikepdf; import msoffcrypto; print('Cracking libraries: OK')"
if %errorlevel% neq 0 (
    echo WARNING: Cracking libraries installation may have issues
    echo You may need to install pikepdf and msoffcrypto-tool manually
) else (
    echo OK: Cracking libraries installed
)
echo.

echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo You can now run the system with:
echo   python main_pipeline.py
echo.
echo Or start with a quick test:
echo   python main_pipeline.py --models lstm --num-passwords 10000
echo.
echo For more information, see README.md and QUICKSTART.md
echo.
pause

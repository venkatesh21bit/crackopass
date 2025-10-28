@echo off
REM Complete Setup and Run Script for AI Password Cracking System
REM Creates virtual environment, installs dependencies, and runs the system

echo ============================================================
echo AI Password Cracking System - Complete Setup
echo ============================================================
echo.

REM Check if Python is installed
echo [1/6] Checking Python installation...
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

REM Create virtual environment
echo [2/6] Creating virtual environment...
if exist "venv" (
    echo Virtual environment already exists. Skipping creation.
) else (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        echo Make sure you have Python venv module installed
        pause
        exit /b 1
    )
    echo OK: Virtual environment created
)
echo.

REM Activate virtual environment
echo [3/6] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo OK: Virtual environment activated
echo.

REM Upgrade pip
echo [4/6] Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Ask user about GPU support
echo [5/6] Installing PyTorch...
echo.
echo Do you have an NVIDIA GPU?
echo 1. Yes - Install PyTorch with CUDA 11.8 support (recommended for GPU)
echo 2. No  - Install PyTorch CPU version (works on any computer)
echo.
set /p gpu_choice="Enter your choice (1 or 2): "

if "%gpu_choice%"=="1" (
    echo Installing PyTorch with GPU support...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else (
    echo Installing PyTorch CPU version...
    pip install torch torchvision torchaudio
)

if %errorlevel% neq 0 (
    echo ERROR: Failed to install PyTorch
    echo Please check your internet connection and try again
    pause
    exit /b 1
)
echo.

REM Install other requirements
echo [6/6] Installing other dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo ERROR: Failed to install requirements
    echo Please check requirements.txt and try again
    pause
    exit /b 1
)
echo.

REM Verify installation
echo ============================================================
echo Verifying installation...
echo ============================================================
echo.

python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('Device:', 'GPU' if torch.cuda.is_available() else 'CPU')"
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

python -c "import pikepdf; print('pikepdf: OK')"
if %errorlevel% neq 0 (
    echo WARNING: pikepdf not installed. PDF cracking may not work optimally.
    echo Falling back to PyPDF2 if available.
)

python -c "import msoffcrypto; print('msoffcrypto-tool: OK')"
if %errorlevel% neq 0 (
    echo WARNING: msoffcrypto-tool not installed. DOCX cracking may not work.
)
echo.

echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo Virtual environment is activated and ready to use.
echo.
echo What would you like to do?
echo.
echo 1. Run full pipeline (all models, complete process) - ~11 hours GPU / ~96 hours CPU
echo 2. Quick test (LSTM only, 10k passwords) - ~1-2 hours GPU / ~10-12 hours CPU
echo 3. Run preprocessing only (prepare data) - ~15-30 minutes
echo 4. Exit and run manually later
echo.
set /p run_choice="Enter your choice (1-4): "

if "%run_choice%"=="1" (
    echo.
    echo Starting FULL PIPELINE...
    echo This will take approximately 11 hours on GPU or 96 hours on CPU.
    echo.
    timeout /t 5
    python main_pipeline.py
    
) else if "%run_choice%"=="2" (
    echo.
    echo Starting QUICK TEST...
    echo This will take approximately 1-2 hours on GPU or 10-12 hours on CPU.
    echo.
    timeout /t 5
    python main_pipeline.py --models lstm --num-passwords 10000
    
) else if "%run_choice%"=="3" (
    echo.
    echo Starting PREPROCESSING...
    echo This will take approximately 15-30 minutes.
    echo.
    timeout /t 5
    python data_preprocessing.py
    
) else (
    echo.
    echo Setup complete. Virtual environment is activated.
    echo.
    echo To run the system later, use:
    echo   venv\Scripts\activate
    echo   python main_pipeline.py
    echo.
)

echo.
echo ============================================================
echo.
echo To deactivate virtual environment, type: deactivate
echo To reactivate later, run: venv\Scripts\activate.bat
echo.
echo For manual runs:
echo   venv\Scripts\activate
echo   python main_pipeline.py
echo.
pause

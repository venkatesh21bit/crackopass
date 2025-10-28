# PowerShell Setup Script for AI Password Cracking System
# Creates venv, installs dependencies, and runs the system

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "AI Password Cracking System - Complete Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host $pythonVersion -ForegroundColor Green
    Write-Host "OK: Python is installed" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8 or higher from https://www.python.org/" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Create virtual environment
Write-Host "[2/6] Creating virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists. Skipping creation." -ForegroundColor Yellow
} else {
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "OK: Virtual environment created" -ForegroundColor Green
}
Write-Host ""

# Activate virtual environment
Write-Host "[3/6] Activating virtual environment..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
Write-Host "OK: Virtual environment activated" -ForegroundColor Green
Write-Host ""

# Upgrade pip
Write-Host "[4/6] Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip | Out-Null
Write-Host ""

# Install PyTorch
Write-Host "[5/6] Installing PyTorch..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Do you have an NVIDIA GPU?" -ForegroundColor Cyan
Write-Host "1. Yes - Install PyTorch with CUDA 11.8 support (recommended for GPU)" -ForegroundColor White
Write-Host "2. No  - Install PyTorch CPU version (works on any computer)" -ForegroundColor White
Write-Host ""
$gpuChoice = Read-Host "Enter your choice (1 or 2)"

if ($gpuChoice -eq "1") {
    Write-Host "Installing PyTorch with GPU support..." -ForegroundColor Yellow
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
} else {
    Write-Host "Installing PyTorch CPU version..." -ForegroundColor Yellow
    pip install torch torchvision torchaudio
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install PyTorch" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Install other requirements
Write-Host "[6/6] Installing other dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install requirements" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Verify installation
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Verifying installation..." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('Device:', 'GPU' if torch.cuda.is_available() else 'CPU')"
Write-Host ""

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Virtual environment is activated and ready to use." -ForegroundColor Green
Write-Host ""
Write-Host "What would you like to do?" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Run full pipeline (all models) - ~11 hours GPU / ~96 hours CPU" -ForegroundColor White
Write-Host "2. Quick test (LSTM only, 10k passwords) - ~1-2 hours GPU" -ForegroundColor White
Write-Host "3. Run preprocessing only - ~15-30 minutes" -ForegroundColor White
Write-Host "4. Exit and run manually later" -ForegroundColor White
Write-Host ""
$runChoice = Read-Host "Enter your choice (1-4)"

switch ($runChoice) {
    "1" {
        Write-Host ""
        Write-Host "Starting FULL PIPELINE..." -ForegroundColor Yellow
        Write-Host "This will take approximately 11 hours on GPU or 96 hours on CPU." -ForegroundColor Yellow
        Write-Host ""
        Start-Sleep -Seconds 3
        python main_pipeline.py
    }
    "2" {
        Write-Host ""
        Write-Host "Starting QUICK TEST..." -ForegroundColor Yellow
        Write-Host "This will take approximately 1-2 hours on GPU." -ForegroundColor Yellow
        Write-Host ""
        Start-Sleep -Seconds 3
        python main_pipeline.py --models lstm --num-passwords 10000
    }
    "3" {
        Write-Host ""
        Write-Host "Starting PREPROCESSING..." -ForegroundColor Yellow
        Write-Host "This will take approximately 15-30 minutes." -ForegroundColor Yellow
        Write-Host ""
        Start-Sleep -Seconds 3
        python data_preprocessing.py
    }
    default {
        Write-Host ""
        Write-Host "Setup complete. Virtual environment is activated." -ForegroundColor Green
        Write-Host ""
        Write-Host "To run the system later, use:" -ForegroundColor Cyan
        Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
        Write-Host "  python main_pipeline.py" -ForegroundColor White
        Write-Host ""
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To deactivate virtual environment, type: deactivate" -ForegroundColor Yellow
Write-Host "To reactivate later, run: .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host ""
Read-Host "Press Enter to exit"

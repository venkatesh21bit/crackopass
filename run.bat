@echo off
REM Quick run script for AI Password Cracking System

echo ============================================================
echo AI-Powered Password Cracking System
echo ============================================================
echo.
echo This will run the complete password cracking pipeline.
echo.
echo Expected duration:
echo   - With GPU: 6-12 hours
echo   - With CPU: 40-80 hours
echo.
echo Choose what to run:
echo.
echo 1. Full pipeline (all models, complete process)
echo 2. Quick test (LSTM only, 10k passwords)
echo 3. Custom options
echo 4. Skip preprocessing (if already done)
echo 5. Skip training (use existing models)
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo Running FULL PIPELINE...
    python main_pipeline.py
    
) else if "%choice%"=="2" (
    echo.
    echo Running QUICK TEST...
    python main_pipeline.py --models lstm --num-passwords 10000
    
) else if "%choice%"=="3" (
    echo.
    echo Available models: lstm, gru, transformer, passgan
    set /p models="Enter models to train (space-separated): "
    set /p numpwd="Enter number of passwords per model: "
    echo.
    echo Running with custom options...
    python main_pipeline.py --models %models% --num-passwords %numpwd%
    
) else if "%choice%"=="4" (
    echo.
    echo Running with SKIP PREPROCESSING...
    python main_pipeline.py --skip-preprocessing
    
) else if "%choice%"=="5" (
    echo.
    echo Running with SKIP TRAINING...
    python main_pipeline.py --skip-training
    
) else (
    echo Invalid choice. Running full pipeline...
    python main_pipeline.py
)

echo.
echo ============================================================
echo Pipeline execution completed!
echo ============================================================
echo.
echo Check the results folder for reports and analysis.
echo.
pause

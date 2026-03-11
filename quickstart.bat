@echo off
REM Quick Start Script for FraudNet-X (Windows)
REM This script sets up and runs FraudNet-X

echo ============================================================
echo FraudNet-X: Quick Start Script
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

echo [1/6] Checking Python installation...
python --version
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [2/6] Creating virtual environment...
    python -m venv venv
) else (
    echo [2/6] Virtual environment already exists.
)
echo.

REM Activate virtual environment
echo [3/6] Activating virtual environment...
call venv\Scripts\activate
echo.

REM Install dependencies
echo [4/6] Installing dependencies...
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
echo Dependencies installed.
echo.

REM Check if data exists
if not exist "data\creditcard.csv" (
    echo [5/6] Dataset not found. Please download it first.
    echo.
    echo Options:
    echo   1. Run: python download_data.py
    echo   2. Manual download from: https://www.kaggle.com/mlg-ulb/creditcardfraud
    echo.
    pause
    exit /b 1
) else (
    echo [5/6] Dataset found.
)
echo.

REM Check if models exist
if not exist "models\xgboost_model.pkl" (
    echo [6/6] Models not found. Training models...
    echo This will take 15-30 minutes...
    echo.
    python src\utils\train.py --data_path data\creditcard.csv --output_dir models
) else (
    echo [6/6] Models already trained.
)
echo.

echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo Choose an option:
echo   1. Start API Server
echo   2. Launch Dashboard
echo   3. Run Tests
echo   4. Exit
echo.

set /p choice="Enter choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo Starting API Server...
    cd api
    python main.py
) else if "%choice%"=="2" (
    echo.
    echo Launching Dashboard...
    cd dashboard
    streamlit run app.py
) else if "%choice%"=="3" (
    echo.
    echo Running Tests...
    pytest tests\ -v
) else (
    echo.
    echo Exiting...
)

pause

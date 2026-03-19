@echo off
title At-Risk Student System Launcher
color 0A
echo.
echo ========================================
echo   AT-RISK STUDENT IDENTIFICATION SYSTEM
echo ========================================
echo.
echo Starting the system...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if we're in the right directory
if not exist "app.py" (
    echo ERROR: app.py not found
    echo Please run this script from the project directory
    pause
    exit /b 1
)

REM Check if required packages are installed
echo Checking dependencies...
python -c "import flask, pandas, sklearn, imblearn" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install flask pandas scikit-learn imbalanced-learn
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Start the application
echo.
echo Starting the web server...
echo.
echo ========================================
echo   SYSTEM IS RUNNING
echo ========================================
echo.
echo Open your browser and go to:
echo   http://localhost:5000
echo.
echo Press CTRL+C to stop the server
echo.
echo ========================================
echo.

python app.py

echo.
echo System stopped. Press any key to exit...
pause >nul

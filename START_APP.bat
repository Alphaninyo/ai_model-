@echo off
echo =====================================================
echo   AT-RISK STUDENT IDENTIFICATION SYSTEM - Group 8
echo =====================================================
echo.

REM Check if venv exists, create if not
IF NOT EXIST "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo Starting the app...
echo Open your browser at: http://localhost:5000
echo Press CTRL+C to stop.
echo.

python app.py
pause

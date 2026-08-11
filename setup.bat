@echo off
echo ========================================
echo Gig Works Platform - Setup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/5] Upgrading pip...
python -m pip install --upgrade pip

echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [5/5] Creating upload directories...
if not exist "static\uploads\profiles" mkdir static\uploads\profiles
if not exist "static\uploads\documents" mkdir static\uploads\documents
if not exist "static\uploads\jobs" mkdir static\uploads\jobs
if not exist "static\uploads\chat" mkdir static\uploads\chat

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo NEXT STEPS:
echo 1. Install and configure MySQL
echo 2. Create database: gigworks_db
echo 3. Import schema: mysql -u root -p gigworks_db ^< database\schema.sql
echo 4. Update .env file with your database credentials
echo 5. Run: python app.py
echo.
echo For detailed instructions, see README.md
echo.
pause

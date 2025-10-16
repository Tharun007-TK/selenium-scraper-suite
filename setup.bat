@echo off
REM Selenium Scraper Setup Script for Windows

echo ========================================
echo Selenium Web Scraper - Setup Script
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv scraper_env
call scraper_env\Scripts\activate.bat

echo [2/5] Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

echo [3/5] Installing project dependencies...
pip install -r requirements.txt

echo [4/5] Creating environment configuration...
if not exist .env (
    copy .env.example .env
    echo.
    echo Created .env file - please update CHROMEDRIVER_PATH
)

echo [5/5] Initializing database...
python -c "from selenium_scraper.core.database import DatabaseManager; db = DatabaseManager(); db.init_db(); print('Database initialized successfully')"

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Update .env with your ChromeDriver path
echo 2. Run API: python run.py api
echo 3. In another terminal, run: streamlit run frontend/dashboard.py
echo 4. Open http://localhost:8501 in your browser
echo.
echo For more information, see README.md
echo ========================================

pause

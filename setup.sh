#!/bin/bash
# Selenium Scraper Setup Script for Linux/macOS

echo "========================================"
echo "Selenium Web Scraper - Setup Script"
echo "========================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "[1/5] Creating virtual environment..."
python3 -m venv scraper_env
source scraper_env/bin/activate

echo "[2/5] Upgrading pip..."
python -m pip install --upgrade pip setuptools wheel

echo "[3/5] Installing project dependencies..."
pip install -r requirements.txt

echo "[4/5] Creating environment configuration..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo ""
    echo "Created .env file - please update CHROMEDRIVER_PATH"
fi

echo "[5/5] Initializing database..."
python -c "from selenium_scraper.core.database import DatabaseManager; db = DatabaseManager(); db.init_db(); print('Database initialized successfully')"

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Update .env with your ChromeDriver path"
echo "2. Run API: python run.py api"
echo "3. In another terminal, run: streamlit run frontend/dashboard.py"
echo "4. Open http://localhost:8501 in your browser"
echo ""
echo "For more information, see README.md"
echo "========================================"

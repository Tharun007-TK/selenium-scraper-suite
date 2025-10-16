# 🚀 Quick Start Guide

## 5-Minute Setup

### Step 1: Download ChromeDriver
- Visit: https://chromedriver.chromium.org/
- Download version matching your Chrome browser
- Extract to your project folder or PATH

### Step 2: Run Setup

**Windows:**
```batch
setup.bat
```

**Linux/macOS:**
```bash
bash setup.sh
```

### Step 3: Configure

Edit `.env` and update:
```env
CHROMEDRIVER_PATH=./chromedriver.exe
# or full path: C:\path\to\chromedriver.exe
```

### Step 4: Start Application

Open 2 terminals:

**Terminal 1 (API):**
```bash
python run.py api
```

**Terminal 2 (Dashboard):**
```bash
streamlit run frontend/dashboard.py
```

### Step 5: Open Dashboard
Visit: **http://localhost:8501**

---

## 📱 Using the Dashboard

1. **Enter GitHub collection URL**
   ```
   https://github.com/collections/machine-learning
   ```

2. **Click "Start Scraping"** button

3. **Monitor progress** in real-time

4. **View results** in table format

5. **Export data** as CSV or JSON

---

## 🔧 Command Line Usage

### Scrape from CLI
```bash
selenium-scraper scrape https://github.com/collections/machine-learning --output results.csv
```

### View Jobs
```bash
selenium-scraper list-jobs
```

### Run Just API
```bash
selenium-scraper api
```

### Run Just Dashboard
```bash
selenium-scraper ui
```

---

## 🐛 Troubleshooting

### Chrome/ChromeDriver not found
```
1. Download ChromeDriver from https://chromedriver.chromium.org/
2. Update CHROMEDRIVER_PATH in .env
3. Restart application
```

### Port already in use
```bash
# Change API port in .env
API_PORT=8001

# Change Streamlit port
streamlit run frontend/dashboard.py --server.port=8502
```

### Database locked
```bash
# Delete old database and reinitialize
rm data/scraper.db
python -c "from selenium_scraper.core.database import DatabaseManager; DatabaseManager().init_db()"
```

### API not responding
```bash
# Check API is running on http://localhost:8000/docs
# Restart both terminal windows
# Check logs in logs/scraper.log
```

---

## 📚 Documentation

- **Full Docs**: See `README.md`
- **Deployment**: See `DEPLOYMENT.md`
- **Migration Info**: See `MIGRATION.md`
- **API Docs**: http://localhost:8000/docs (when running)

---

## 🌐 API Examples

### Start scraping via HTTP

```bash
curl -X POST http://localhost:8000/api/scrape \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://github.com/collections/machine-learning\", \"headless\": false}"
```

### Get jobs list

```bash
curl http://localhost:8000/api/jobs | python -m json.tool
```

### Get specific job

```bash
curl http://localhost:8000/api/jobs/1 | python -m json.tool
```

### Export results to CSV

```bash
curl http://localhost:8000/api/jobs/1/projects > results.json
```

---

## 🐳 Docker Usage

### Build
```bash
docker build -t selenium-scraper .
```

### Run
```bash
docker run -p 8000:8000 -p 8501:8501 selenium-scraper
```

### With Docker Compose
```bash
docker-compose up
```

---

## ✅ Success Checklist

- [ ] ChromeDriver downloaded and configured
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -e .[dev,ui]`)
- [ ] Database initialized
- [ ] API running on port 8000
- [ ] Dashboard running on port 8501
- [ ] Can access http://localhost:8501
- [ ] Can start a scraping job
- [ ] Can view results

---

## 🆘 Need Help?

1. Check `README.md` for detailed documentation
2. Review `logs/scraper.log` for error messages
3. Visit API docs at http://localhost:8000/docs
4. Check sample tests in `tests/test_scraper.py`

---

**You're all set! Happy scraping! 🕷️**

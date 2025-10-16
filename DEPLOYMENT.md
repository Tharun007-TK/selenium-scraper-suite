# Deployment Guide

## Quick Start

### 1. Local Development

```bash
# Navigate to project
cd "d:\Projects\Web Scraping\Selenium"

# Create virtual environment
python -m venv scraper_env
scraper_env\Scripts\activate

# Install dependencies
pip install -e .[dev,ui]

# Copy environment template
copy .env.example .env

# Update .env with your ChromeDriver path
```

### 2. Run Locally

**Terminal 1 - API Server:**
```bash
python run.py api
```

**Terminal 2 - Streamlit Dashboard:**
```bash
streamlit run frontend/dashboard.py
```

Then open `http://localhost:8501` in your browser.

## Production Deployment

### Windows Deployment

1. **Install Python 3.11+**
2. **Download ChromeDriver** matching your Chrome version
3. **Setup Service** (using NSSM - Non-Sucking Service Manager)

```powershell
# Download NSSM from https://nssm.cc/download
# Install as Windows service
nssm install SeleniumScraperAPI "python -m uvicorn selenium_scraper.api.app:app --host 0.0.0.0 --port 8000"
nssm start SeleniumScraperAPI

# View service logs
nssm get SeleniumScraperAPI stdout
```

### Docker Deployment

1. **Build Image:**
```bash
docker build -t selenium-scraper:latest .
```

2. **Run Container:**
```bash
docker run -d \
  --name selenium-scraper \
  -p 8000:8000 \
  -p 8501:8501 \
  -e CHROMEDRIVER_PATH=/usr/bin/chromedriver \
  -e DATABASE_URL=sqlite:///./data/scraper.db \
  selenium-scraper
```

### Docker Compose Stack

```bash
docker-compose up -d
```

Access:
- API: `http://localhost:8000`
- Dashboard: `http://localhost:8501`

### Cloud Deployment (AWS/GCP/Azure)

#### Using AWS EC2

1. Launch Ubuntu 22.04 instance
2. Install dependencies:
```bash
sudo apt-get update
sudo apt-get install python3.11 chromium chromium-driver git
git clone <your-repo>
cd selenium-scraper
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

3. Use systemd service file (create `/etc/systemd/system/selenium-scraper.service`):
```ini
[Unit]
Description=Selenium Web Scraper API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/selenium-scraper
ExecStart=/home/ubuntu/selenium-scraper/venv/bin/python -m uvicorn selenium_scraper.api.app:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

4. Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable selenium-scraper
sudo systemctl start selenium-scraper
```

#### Using Heroku (with Docker)

1. Create `heroku.yml`:
```yaml
build:
  docker:
    web: Dockerfile
run:
  web: uvicorn selenium_scraper.api.app:app --host 0.0.0.0 --port $PORT
```

2. Deploy:
```bash
heroku create selenium-scraper
heroku stack:set container
git push heroku main
```

### Kubernetes Deployment

1. **Build and push image:**
```bash
docker build -t myregistry/selenium-scraper:latest .
docker push myregistry/selenium-scraper:latest
```

2. **Create deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: selenium-scraper-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: selenium-scraper
  template:
    metadata:
      labels:
        app: selenium-scraper
    spec:
      containers:
      - name: api
        image: myregistry/selenium-scraper:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          value: postgresql://user:pass@postgres:5432/scraper
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
---
apiVersion: v1
kind: Service
metadata:
  name: selenium-scraper-service
spec:
  type: LoadBalancer
  ports:
  - port: 8000
    targetPort: 8000
  selector:
    app: selenium-scraper
```

3. **Deploy:**
```bash
kubectl apply -f deployment.yaml
```

## Monitoring & Logging

### Setup Logging

Logs are automatically saved to `logs/scraper.log` with rotation.

View logs:
```bash
tail -f logs/scraper.log
```

### Monitor with Prometheus (optional)

Add to `pyproject.toml`:
```toml
prometheus-client = ">=0.17.0"
```

## Scaling Considerations

1. **Database**: Switch from SQLite to PostgreSQL
```env
DATABASE_URL=postgresql://user:password@localhost/scraper_db
```

2. **Concurrency**: Use Gunicorn with multiple workers
```bash
gunicorn selenium_scraper.api.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --max-requests 1000 \
  --max-requests-jitter 100
```

3. **Caching**: Add Redis for job caching
```env
REDIS_URL=redis://localhost:6379
```

4. **Task Queue**: Use Celery for async tasks
```bash
celery -A selenium_scraper.tasks worker --loglevel=info
```

## Backup & Recovery

### Database Backup

**SQLite:**
```bash
cp data/scraper.db data/scraper_backup_$(date +%Y%m%d).db
```

**PostgreSQL:**
```bash
pg_dump postgresql://user:pass@localhost/scraper_db > backup.sql
```

### Restore

**PostgreSQL:**
```bash
psql postgresql://user:pass@localhost/scraper_db < backup.sql
```

## Security Best Practices

1. **Environment Variables**: Use `.env` files (never commit)
2. **HTTPS**: Use reverse proxy (nginx) with SSL/TLS
3. **Authentication**: Add API key auth for production
4. **Rate Limiting**: Implement rate limits on endpoints
5. **Input Validation**: Pydantic handles validation
6. **CORS**: Restrict to known domains in production

## Troubleshooting

### Service won't start
```bash
# Check logs
journalctl -u selenium-scraper -f

# Manually test
python -m selenium_scraper.api.app:app
```

### Database connection issues
```bash
# Test connection
python -c "from selenium_scraper.core.database import DatabaseManager; db = DatabaseManager(); db.init_db()"
```

### ChromeDriver not found
```bash
# Ensure ChromeDriver is in PATH or update CHROMEDRIVER_PATH in .env
which chromedriver  # Linux/Mac
where chromedriver  # Windows
```

## Performance Tuning

### Selenium Optimization
- Use headless mode for faster scraping
- Increase implicit waits only if needed
- Disable images to speed up page loads

### API Optimization
- Use async endpoints
- Implement caching
- Add request/response compression
- Monitor with profiling tools

### Database Optimization
- Create indexes on frequently queried columns
- Use connection pooling
- Regular maintenance (VACUUM, ANALYZE)

## Maintenance

### Regular Tasks
- Monitor disk space and logs
- Backup database regularly
- Update ChromeDriver version
- Review and update dependencies
- Monitor API performance metrics

### Scheduled Tasks
```bash
# Daily backup at 2 AM
0 2 * * * /path/to/backup.sh

# Weekly log rotation
0 0 * * 0 /usr/sbin/logrotate /etc/logrotate.d/selenium-scraper
```

## Support

For issues or questions:
- Check logs in `logs/scraper.log`
- Review README.md
- Check configuration in `.env`
- Test manually with CLI tools

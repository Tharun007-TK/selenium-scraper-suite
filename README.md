# Selenium Web Scraper - Production Ready

A fully-featured, production-ready web scraping application built with **Selenium**, **FastAPI**, and **Streamlit**.

## Features

✨ **Core Features**
- Web scraping with Selenium WebDriver
- Real-time scraping status monitoring
- Automatic retry logic with exponential backoff
- Headless and incognito mode support
- Comprehensive error handling and logging

🌐 **Backend**
- RESTful API with FastAPI
- Async request handling
- Pydantic validation for requests/responses
- CORS enabled for frontend integration

💾 **Database**
- SQLAlchemy ORM
- SQLite (default) or PostgreSQL support
- Job tracking and history
- Project data persistence

📊 **Frontend**
- Interactive Streamlit dashboard
- Real-time job progress monitoring
- Results filtering and search
- Data export (CSV/JSON)
- Analytics and statistics

🧪 **Development**
- Comprehensive pytest test suite
- Type hints throughout codebase
- Pre-commit hooks with black/ruff
- Docker support
- GitHub Actions CI/CD

## Installation

### Prerequisites
- Python 3.9+
- Chrome browser
- ChromeDriver (latest version)

### Setup

1. **Clone the repository**
```bash
cd "d:\Projects\Web Scraping\Selenium"
```

2. **Create virtual environment**
```bash
python -m venv scraper_env
scraper_env\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -e .[dev,ui]
```

4. **Configure environment**
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```env
CHROMEDRIVER_PATH=./chromedriver.exe
API_HOST=0.0.0.0
API_PORT=8000
DATABASE_URL=sqlite:///./data/scraper.db
```

## Usage

### Command Line Interface

**Scrape a single collection:**
```bash
selenium-scraper scrape https://github.com/collections/machine-learning --output results.csv
```

**Start API server:**
```bash
selenium-scraper api
```

**Start dashboard:**
```bash
selenium-scraper ui
```

**List all jobs:**
```bash
selenium-scraper list-jobs
```

### API Endpoints

**Start scraping:**
```bash
curl -X POST http://localhost:8000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://github.com/collections/machine-learning",
    "headless": false,
    "incognito": true
  }'
```

**Get all jobs:**
```bash
curl http://localhost:8000/api/jobs
```

**Get job details:**
```bash
curl http://localhost:8000/api/jobs/{job_id}
```

**Get job projects:**
```bash
curl http://localhost:8000/api/jobs/{job_id}/projects
```

**Health check:**
```bash
curl http://localhost:8000/api/health
```

### Dashboard

1. Start the API server:
```bash
selenium-scraper api
```

2. In another terminal, start the dashboard:
```bash
selenium-scraper ui
```

3. Open browser to `http://localhost:8501`

## Project Structure

```
.
├── src/selenium_scraper/          # Main package
│   ├── api/                       # FastAPI application
│   │   ├── app.py                # FastAPI app setup
│   │   ├── routes.py             # API endpoints
│   │   └── schemas.py            # Pydantic models
│   ├── core/                      # Core functionality
│   │   ├── scraper.py            # Selenium scraper
│   │   ├── database.py           # Database models and operations
│   │   └── __init__.py
│   ├── config.py                 # Configuration management
│   ├── logger.py                 # Logging setup
│   └── cli.py                    # Command-line interface
├── frontend/
│   └── dashboard.py              # Streamlit dashboard
├── tests/
│   └── test_scraper.py           # Unit tests
├── data/                         # Data directory
├── logs/                         # Log files
├── pyproject.toml                # Project configuration
├── .env.example                  # Environment template
└── README.md                     # This file
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CHROMEDRIVER_PATH` | `./chromedriver.exe` | Path to ChromeDriver executable |
| `HEADLESS` | `false` | Run browser without UI |
| `INCOGNITO` | `true` | Run in private browsing mode |
| `TIMEOUT` | `30` | Selenium timeout in seconds |
| `API_HOST` | `0.0.0.0` | API server host |
| `API_PORT` | `8000` | API server port |
| `DATABASE_URL` | `sqlite:///./data/scraper.db` | Database connection URL |
| `MAX_RETRIES` | `3` | Maximum retry attempts |
| `RETRY_DELAY` | `5` | Delay between retries in seconds |

## Testing

Run all tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=src/selenium_scraper
```

Run specific test file:
```bash
pytest tests/test_scraper.py -v
```

## Docker Deployment

Build image:
```bash
docker build -t selenium-scraper .
```

Run container:
```bash
docker run -p 8000:8000 -p 8501:8501 selenium-scraper
```

## Production Deployment

### Using Gunicorn + Uvicorn

```bash
pip install gunicorn

gunicorn selenium_scraper.api.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Using Docker Compose

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - DATABASE_URL=postgresql://user:password@db:5432/scraper
    depends_on:
      - db

  dashboard:
    build: .
    ports:
      - "8501:8501"
    command: streamlit run frontend/dashboard.py
    depends_on:
      - api

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=scraper
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## API Documentation

Once the API is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Troubleshooting

### ChromeDriver not found
- Ensure ChromeDriver is in your PATH or update `CHROMEDRIVER_PATH` in `.env`
- Download ChromeDriver: https://chromedriver.chromium.org/

### API connection refused
- Ensure API server is running: `selenium-scraper api`
- Check `API_HOST` and `API_PORT` settings

### Database locked (SQLite)
- SQLite is single-threaded. For production, use PostgreSQL instead.
- Update `DATABASE_URL` to point to PostgreSQL database

### Timeout errors
- Increase `TIMEOUT` value in `.env`
- Check internet connection
- Try increasing `PAGE_LOAD_TIMEOUT`

## Performance Tips

1. **Use headless mode** for faster scraping:
   ```bash
   HEADLESS=true selenium-scraper scrape <url>
   ```

2. **Adjust timeouts** based on your needs:
   ```env
   TIMEOUT=60
   PAGE_LOAD_TIMEOUT=120
   ```

3. **Use PostgreSQL** for concurrent scraping:
   ```env
   DATABASE_URL=postgresql://user:pass@localhost/scraper_db
   ```

4. **Run API with multiple workers**:
   ```bash
   gunicorn ... --workers 4
   ```

## Learning Resources

This project was built with inspiration and guidance from the following resources:

### Web Scraping Fundamentals
- **[Web Scraping 101: What You Need to Know](https://www.byperth.com/2018/04/25/guide-web-scraping-101-what-you-need-to-know-and-how-to-scrape-with-python-selenium-webdriver/)** - Comprehensive guide covering the basics of web scraping with Python and Selenium WebDriver, including best practices and ethical considerations.

### Project-Based Learning
- **[Awesome Project-Based Learning](https://github.com/practical-tutorials/project-based-learning)** - A curated collection of project-based tutorials across multiple programming languages and technologies. This repository provided excellent examples of structuring real-world applications.

### Additional Resources
For those looking to learn more about the technologies used in this project:

- **Selenium Documentation**: https://www.selenium.dev/documentation/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **Streamlit Documentation**: https://docs.streamlit.io/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review test cases for usage examples

## Changelog

### v1.0.0 (2024-10-16)
- Initial release
- Complete Selenium scraper with retry logic
- FastAPI backend with async support
- Streamlit dashboard with real-time monitoring
- SQLAlchemy database models
- Comprehensive test suite
- Docker support

## Acknowledgments

Special thanks to the open-source community and the creators of the tutorials and resources that made this project possible. This project demonstrates practical applications of web scraping techniques while following best practices for production-ready software development.
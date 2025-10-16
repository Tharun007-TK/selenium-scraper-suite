SELENIUM WEB SCRAPER - ARCHITECTURE OVERVIEW
============================================

## SYSTEM ARCHITECTURE

                          ┌──────────────────────┐
                          │   User Browser       │
                          │   localhost:8501     │
                          └──────────┬───────────┘
                                     │
                      ┌──────────────▼──────────────┐
                      │  STREAMLIT DASHBOARD        │
                      │  - UI/UX Layer              │
                      │  - Real-time monitoring     │
                      │  - Data visualization       │
                      │  - Export functionality     │
                      └──────────────┬──────────────┘
                                     │ (HTTP requests)
                      ┌──────────────▼──────────────┐
                      │   FASTAPI BACKEND           │
                      │   - REST API                │
                      │   - Async endpoints         │
                      │   - Input validation        │
                      │   - Error handling          │
                      │   localhost:8000            │
                      └──────────────┬──────────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
         ┌──────────▼────────┐  ┌───▼──────────┐   │
         │  SELENIUM SCRAPER │  │  DATABASE    │   │
         │  - WebDriver      │  │  - SQLAlchemy│   │
         │  - Page parsing   │  │  - ORM       │   │
         │  - Retry logic    │  │  - Persistence  │
         │  - Error handling │  │  - Job tracking │
         └──────────┬────────┘  └───┬──────────┘   │
                    │               │             │
         ┌──────────▼────────┐      │             │
         │  CHROME BROWSER   │      │             │
         │  - WebDriver      │      │          ┌──▼──────────────┐
         │  - JavaScript     │      │          │  CONFIG/LOGGER  │
         │  - DOM parsing    │      │          │  - Settings     │
         └──────────────────┘      │          │  - Logging      │
                                   │          └─────────────────┘
                    ┌──────────────▼────────────────┐
                    │   FILE STORAGE                │
                    │   - data/scraper.db           │
                    │   - logs/scraper.log          │
                    │   - .env configuration        │
                    └───────────────────────────────┘


## APPLICATION LAYERS

┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│                   (Streamlit Dashboard)                      │
│  ┌─────────────┬────────────────┬──────────┬─────────┐      │
│  │  Scraper    │  Job History   │ Analytics│  About  │      │
│  │  UI Tab     │  Tab           │ Tab      │ Tab     │      │
│  └─────────────┴────────────────┴──────────┴─────────┘      │
└────────────────────────────┬──────────────────────────────────┘
                             │
┌────────────────────────────▼──────────────────────────────────┐
│                      API LAYER                                │
│                    (FastAPI Backend)                          │
│  ┌─────────────────────────────────────────────────────┐     │
│  │  /api/scrape         Start scraping job             │     │
│  │  /api/jobs           List all jobs                  │     │
│  │  /api/jobs/{id}      Get job details               │     │
│  │  /api/jobs/{id}/...  Get job projects              │     │
│  │  /api/health         Health check                  │     │
│  └─────────────────────────────────────────────────────┘     │
└────────────────────────────┬──────────────────────────────────┘
                             │
┌────────────────────────────▼──────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                        │
│              ┌──────────────────────────────┐               │
│              │  Scraper (core/scraper.py)   │               │
│              │  - Job execution             │               │
│              │  - Element extraction        │               │
│              │  - Retry logic               │               │
│              │  - Error recovery            │               │
│              └──────────────────────────────┘               │
└────────────────────────────┬──────────────────────────────────┘
                             │
┌────────────────────────────▼──────────────────────────────────┐
│                    DATA ACCESS LAYER                          │
│              ┌──────────────────────────────┐               │
│              │ Database (core/database.py)  │               │
│              │ - Job persistence            │               │
│              │ - Project storage            │               │
│              │ - Query operations           │               │
│              │ - Status tracking            │               │
│              └──────────────────────────────┘               │
└────────────────────────────┬──────────────────────────────────┘
                             │
                ┌────────────▼────────────┐
                │     Database Files      │
                │  (SQLite/PostgreSQL)    │
                └─────────────────────────┘


## MODULE DEPENDENCY GRAPH

                    ┌──────────────────┐
                    │  Streamlit       │
                    │  Dashboard       │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │   FastAPI App    │
                    └────────┬─────────┘
                    ┌────────▼──────────────┐
         ┌──────────┤  API Routes Module   │
         │          └─────────────────────┘
         │
         ├──────────┬─────────┬──────────────────┐
         │          │         │                  │
    ┌────▼──┐ ┌────▼──┐ ┌───▼─────┐ ┌───────▼──┐
    │Scraper│ │Database│ │ Config  │ │ Logger   │
    │Module │ │ Module │ │ Module  │ │ Module   │
    └────┬──┘ └───┬────┘ └────┬────┘ └──────────┘
         │        │           │
    ┌────▼────────▼───────────▼──────────────┐
    │    Common Dependencies                  │
    │  - selenium                             │
    │  - sqlalchemy                           │
    │  - pydantic                             │
    │  - python-dotenv                        │
    │  - fastapi/uvicorn/streamlit           │
    └─────────────────────────────────────────┘


## DATA FLOW DIAGRAM

1. USER INPUT
   │
   └─→ Dashboard (Streamlit)
       │
       ├─→ Get collection URL
       ├─→ Set options (headless, incognito)
       └─→ Send HTTP POST to /api/scrape
           │
2. API PROCESSING
   │
   └─→ FastAPI Route Handler
       │
       ├─→ Validate Pydantic schema
       ├─→ Create job record in database
       ├─→ Update job status → "running"
       └─→ Call scraper.scrape_collection()
           │
3. WEB SCRAPING
   │
   └─→ Selenium Scraper
       │
       ├─→ Create WebDriver
       ├─→ Load collection URL
       ├─→ Wait for elements (WebDriverWait)
       ├─→ Parse project elements
       ├─→ Extract name and URL
       ├─→ Handle errors & retry
       └─→ Return project list
           │
4. DATA STORAGE
   │
   └─→ Database Manager
       │
       ├─→ Add projects to database
       ├─→ Update job project count
       ├─→ Update job status → "completed"
       └─→ Log completion
           │
5. RESPONSE
   │
   └─→ Return to Dashboard
       │
       ├─→ Show success message
       ├─→ Display results in table
       ├─→ Enable CSV/JSON export
       └─→ Update job history


## CONFIGURATION HIERARCHY

Environment (.env)
        ↓
    Settings Class (config.py)
        ↓
    ┌───┴───┬──────┬──────────┐
    │       │      │          │
Scraper  FastAPI DB     Logger
 Config   Config  Config  Config
    │       │      │          │
    └───┬───┴──────┴──────────┘
        │
    Application Runtime


## ERROR HANDLING FLOW

Error Occurs
    ↓
┌─────────────────────────┐
│ Where did it occur?     │
└─────────────────────────┘
    │
    ├─→ Selenium Error
    │   │
    │   ├─→ TimeoutException → Retry up to MAX_RETRIES
    │   ├─→ StaleElement → Skip element, continue
    │   └─→ Other → Log and mark job failed
    │
    ├─→ API Error
    │   │
    │   ├─→ Validation → Return 400 with details
    │   ├─→ Not Found → Return 404
    │   └─→ Server Error → Return 500, log
    │
    ├─→ Database Error
    │   │
    │   ├─→ Connection → Retry connection
    │   └─→ Constraint → Log warning, skip record
    │
    └─→ Configuration Error
        │
        └─→ Log error, show message to user

All errors:
 • Logged with context
 • Timestamped
 • Stored in logs/scraper.log
 • Database recorded if applicable


## DEPLOYMENT TOPOLOGY

LOCAL DEVELOPMENT:
┌─────────────┐       ┌─────────────┐
│ Streamlit   │◄─────►│ FastAPI     │
│ localhost   │       │ localhost   │
│ 8501        │       │ 8000        │
└─────────────┘       └─────────────┘
      ↓                      ↓
┌─────────────┐       ┌─────────────┐
│ SQLite DB   │       │ ChromeDriver│
│ ./data/     │       │ ./chr/      │
└─────────────┘       └─────────────┘


DOCKER DEPLOYMENT:
┌──────────────────────────────────┐
│     Docker Container             │
│  ┌────────┐      ┌────────┐     │
│  │ FastAPI│ ◄──► │Streamlit     │
│  │ 8000   │      │ 8501   │     │
│  └────┬───┘      └────────┘     │
│       │                          │
│  ┌────▼──────┐  ┌────────────┐  │
│  │ SQLite DB │  │ChromeDriver│  │
│  └───────────┘  └────────────┘  │
└──────────────────────────────────┘


CLOUD DEPLOYMENT (AWS/GCP):
┌──────────────────────────────────┐
│     Load Balancer                │
└──────────────────┬───────────────┘
        │
    ┌───┴────┬────────┬────────┐
    │        │        │        │
┌───▼──┐ ┌──▼───┐ ┌──▼───┐ ┌─▼────┐
│ Pod1 │ │ Pod2 │ │ Pod3 │ │ Pod4 │
│ API  │ │ API  │ │ API  │ │ UI   │
└─┬────┘ └──┬───┘ └──┬───┘ └──────┘
  │         │        │
  └────┬────┴────┬───┘
       │         │
   ┌───▼───┐ ┌──▼──────┐
   │PostgreSQL  │ Redis  │
   │Managed DB │ Cache  │
   └───────┘ └─────────┘


## SCALING CONSIDERATIONS

Vertical Scaling (Single Server):
- Increase API workers
- Increase database connections
- Increase memory/CPU

Horizontal Scaling (Multiple Servers):
- Deploy API replicas
- Use load balancer
- Share PostgreSQL database
- Use Redis for caching

Queue-based Scaling:
- Add Celery for async tasks
- Redis as message broker
- Separate worker processes


## SECURITY ARCHITECTURE

┌──────────────────────────────────┐
│   Input Validation (Pydantic)    │
└────────────────┬─────────────────┘
                 │
┌────────────────▼─────────────────┐
│  Rate Limiting & Auth             │
└────────────────┬─────────────────┘
                 │
┌────────────────▼─────────────────┐
│   HTTPS/TLS (Nginx proxy)         │
└────────────────┬─────────────────┘
                 │
┌────────────────▼─────────────────┐
│   Environment Variables (.env)    │
│   (No secrets in code)            │
└────────────────┬─────────────────┘
                 │
┌────────────────▼─────────────────┐
│   Database with Access Control    │
│   (Firewall restricted)          │
└──────────────────────────────────┘


## MONITORING & OBSERVABILITY

┌──────────────────────────────┐
│  Application Logs             │
│  → logs/scraper.log           │
│  → Rotating file handler      │
│  → Level-based filtering      │
└──────────────────────────────┘
        │
        ├─→ ┌──────────────────┐
        │   │ Alert System     │
        │   │ (email/webhook)  │
        │   └──────────────────┘
        │
        ├─→ ┌──────────────────┐
        │   │ Prometheus       │
        │   │ Metrics          │
        │   └──────────────────┘
        │
        └─→ ┌──────────────────┐
            │ ELK Stack        │
            │ (optional)       │
            └──────────────────┘


---
End of Architecture Overview

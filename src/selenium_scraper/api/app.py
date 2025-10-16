"""FastAPI application main module"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from selenium_scraper.api.routes import router
from selenium_scraper.core.database import DatabaseManager
from selenium_scraper.config import settings
from selenium_scraper.logger import setup_logger

logger = setup_logger(__name__)

# Initialize database
db_manager = DatabaseManager()
try:
    db_manager.init_db()
except Exception as e:
    logger.warning(f"Database initialization failed, will retry: {e}")

# Create FastAPI app
app = FastAPI(
    title="Selenium Scraper API",
    description="Production-ready web scraping API with FastAPI",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("Starting Selenium Scraper API...")
    logger.info(f"API running on {settings.API_HOST}:{settings.API_PORT}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Shutting down Selenium Scraper API...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Selenium Scraper API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }

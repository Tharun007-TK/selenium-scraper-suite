"""API routes for web scraping"""

from fastapi import APIRouter, HTTPException, Query
from typing import List

from selenium_scraper.api.schemas import (
    ScrapeRequestSchema,
    JobResponseSchema,
    ScrapingJobSchema,
    ProjectSchema,
    ErrorResponseSchema,
)
from selenium_scraper.core.database import DatabaseManager
from selenium_scraper.core.scraper import GitHubProjectScraper
from selenium_scraper.logger import setup_logger

logger = setup_logger(__name__)
router = APIRouter(prefix="/api", tags=["scraping"])
db_manager = DatabaseManager()


@router.post("/scrape", response_model=JobResponseSchema)
async def scrape_collection(request: ScrapeRequestSchema) -> JobResponseSchema:
    """
    Start a scraping job for a GitHub collection

    Args:
        request: Scrape request with collection URL

    Returns:
        Job ID and status
    """
    try:
        # Create job in database
        job = db_manager.create_job(str(request.url))

        # Update status to running
        db_manager.update_job_status(job.id, "running")

        # Perform scraping
        try:
            scraper = GitHubProjectScraper(
                headless=request.headless, incognito=request.incognito
            )
            with scraper:
                projects = scraper.scrape_collection(str(request.url))

            # Store projects in database
            db_manager.add_projects(job.id, projects)

            # Update job status
            db_manager.update_job_status(job.id, "completed")

            logger.info(f"Job {job.id} completed with {len(projects)} projects")

            return JobResponseSchema(
                job_id=job.id,
                status="completed",
                message=f"Successfully scraped {len(projects)} projects",
            )

        except Exception as e:
            db_manager.update_job_status(job.id, "failed", str(e))
            logger.error(f"Job {job.id} failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    except Exception as e:
        logger.error(f"Failed to create scraping job: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/jobs", response_model=List[ScrapingJobSchema])
async def list_jobs(limit: int = Query(100, ge=1, le=1000)) -> List[ScrapingJobSchema]:
    """
    List all scraping jobs

    Args:
        limit: Maximum number of jobs to return

    Returns:
        List of scraping jobs
    """
    try:
        jobs = db_manager.get_all_jobs(limit=limit)
        return jobs
    except Exception as e:
        logger.error(f"Failed to list jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs/{job_id}", response_model=ScrapingJobSchema)
async def get_job(job_id: int) -> ScrapingJobSchema:
    """
    Get job details

    Args:
        job_id: Job ID

    Returns:
        Job details
    """
    try:
        job = db_manager.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        return job
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get job {job_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs/{job_id}/projects", response_model=List[ProjectSchema])
async def get_job_projects(job_id: int) -> List[ProjectSchema]:
    """
    Get all projects for a job

    Args:
        job_id: Job ID

    Returns:
        List of projects
    """
    try:
        job = db_manager.get_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

        projects = db_manager.get_projects_by_job(job_id)
        return projects
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get projects for job {job_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Scraper API is running"}

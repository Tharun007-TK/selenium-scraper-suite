"""Pydantic models for API requests and responses"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, HttpUrl


class ProjectSchema(BaseModel):
    """Project data schema"""

    id: Optional[int] = None
    name: str
    url: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: Optional[int] = None
    scraped_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ScrapingJobSchema(BaseModel):
    """Scraping job schema"""

    id: Optional[int] = None
    url: str
    status: str
    created_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    project_count: int = 0

    class Config:
        from_attributes = True


class ScrapeRequestSchema(BaseModel):
    """Request to scrape a collection"""

    url: HttpUrl
    headless: bool = False
    incognito: bool = True


class JobResponseSchema(BaseModel):
    """Response for job operations"""

    job_id: int
    status: str
    message: str


class ErrorResponseSchema(BaseModel):
    """Error response schema"""

    detail: str
    error_code: Optional[str] = None

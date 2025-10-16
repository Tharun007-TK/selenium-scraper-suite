"""Database models and operations"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from selenium_scraper.config import settings
from selenium_scraper.logger import setup_logger

logger = setup_logger(__name__)

Base = declarative_base()


class ScrapingJob(Base):
    """Model for scraping jobs"""

    __tablename__ = "scraping_jobs"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    status = Column(String, default="pending")  # pending, running, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    project_count = Column(Integer, default=0)


class Project(Base):
    """Model for scraped projects"""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, index=True)
    name = Column(String, index=True)
    url = Column(String, unique=True, index=True)
    description = Column(Text, nullable=True)
    language = Column(String, nullable=True)
    stars = Column(Integer, nullable=True)
    scraped_at = Column(DateTime, default=datetime.utcnow)


class DatabaseManager:
    """Database connection and operations manager"""

    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize database manager

        Args:
            database_url: SQLAlchemy database URL
        """
        self.database_url = database_url or settings.DATABASE_URL
        self.engine = create_engine(
            self.database_url,
            connect_args={"check_same_thread": False} if "sqlite" in self.database_url else {},
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    def init_db(self) -> None:
        """Initialize database tables"""
        try:
            # For SQLite, check if database is corrupted and delete it
            if "sqlite" in self.database_url:
                try:
                    # Try to ping the database
                    with self.engine.connect() as conn:
                        conn.execute("SELECT 1")
                except Exception as e:
                    logger.warning(f"Database corrupted or invalid: {e}")
                    # Try to remove the corrupted database file
                    import os
                    db_path = self.database_url.replace("sqlite:///", "")
                    if os.path.exists(db_path):
                        try:
                            os.remove(db_path)
                            logger.info(f"Deleted corrupted database file: {db_path}")
                            # Recreate engine to use new database
                            self.engine = create_engine(
                                self.database_url,
                                connect_args={"check_same_thread": False}
                            )
                        except Exception as remove_err:
                            logger.error(f"Failed to delete database file: {remove_err}")
            
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    def get_session(self) -> Session:
        """Get a database session"""
        return self.SessionLocal()

    def create_job(self, url: str) -> ScrapingJob:
        """Create a new scraping job"""
        session = self.get_session()
        try:
            job = ScrapingJob(url=url, status="pending")
            session.add(job)
            session.commit()
            session.refresh(job)
            logger.info(f"Created scraping job {job.id} for {url}")
            return job
        finally:
            session.close()

    def update_job_status(self, job_id: int, status: str, error_message: Optional[str] = None) -> None:
        """Update job status"""
        session = self.get_session()
        try:
            job = session.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
            if job:
                job.status = status
                if status == "running":
                    job.started_at = datetime.utcnow()
                elif status in ["completed", "failed"]:
                    job.completed_at = datetime.utcnow()
                if error_message:
                    job.error_message = error_message
                session.commit()
                logger.info(f"Updated job {job_id} status to {status}")
        finally:
            session.close()

    def add_projects(self, job_id: int, projects: List[dict]) -> int:
        """Add projects to database"""
        session = self.get_session()
        try:
            count = 0
            for project_data in projects:
                try:
                    project = Project(
                        job_id=job_id,
                        name=project_data.get("name"),
                        url=project_data.get("url"),
                        description=project_data.get("description"),
                        language=project_data.get("language"),
                        stars=project_data.get("stars"),
                    )
                    session.add(project)
                    count += 1
                except Exception as e:
                    logger.warning(f"Failed to add project: {e}")

            session.commit()

            # Update project count in job
            job = session.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
            if job:
                job.project_count = count
                session.commit()

            logger.info(f"Added {count} projects for job {job_id}")
            return count
        finally:
            session.close()

    def get_job(self, job_id: int) -> Optional[ScrapingJob]:
        """Get job by ID"""
        session = self.get_session()
        try:
            return session.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
        finally:
            session.close()

    def get_projects_by_job(self, job_id: int) -> List[Project]:
        """Get all projects for a job"""
        session = self.get_session()
        try:
            return session.query(Project).filter(Project.job_id == job_id).all()
        finally:
            session.close()

    def get_all_jobs(self, limit: int = 100) -> List[ScrapingJob]:
        """Get all scraping jobs"""
        session = self.get_session()
        try:
            return (
                session.query(ScrapingJob)
                .order_by(ScrapingJob.created_at.desc())
                .limit(limit)
                .all()
            )
        finally:
            session.close()

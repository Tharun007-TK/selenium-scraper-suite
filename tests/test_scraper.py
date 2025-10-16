"""Tests for the scraper module"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from selenium_scraper.core.scraper import GitHubProjectScraper
from selenium_scraper.core.database import DatabaseManager, ScrapingJob, Project


class TestGitHubProjectScraper:
    """Test cases for GitHubProjectScraper"""

    def test_scraper_initialization(self):
        """Test scraper initialization"""
        scraper = GitHubProjectScraper()
        assert scraper.driver is None
        assert scraper.wait is None

    def test_scraper_context_manager(self):
        """Test scraper as context manager"""
        with patch("selenium_scraper.core.scraper.webdriver.Chrome"):
            with GitHubProjectScraper() as scraper:
                assert scraper.driver is not None

    @patch("selenium_scraper.core.scraper.webdriver.Chrome")
    def test_scraper_start_stop(self, mock_chrome):
        """Test scraper start and stop"""
        scraper = GitHubProjectScraper()
        scraper.start()
        assert scraper.driver is not None
        assert scraper.wait is not None

        scraper.stop()
        assert scraper.driver is None
        assert scraper.wait is None

    def test_scrape_collection_not_initialized(self):
        """Test scrape without initialization"""
        scraper = GitHubProjectScraper()
        with pytest.raises(RuntimeError):
            scraper.scrape_collection("https://example.com")


class TestDatabaseManager:
    """Test cases for DatabaseManager"""

    @pytest.fixture
    def db_manager(self):
        """Create in-memory database for testing"""
        return DatabaseManager("sqlite:///:memory:")

    def test_database_initialization(self, db_manager):
        """Test database initialization"""
        db_manager.init_db()
        # Should not raise any errors

    def test_create_job(self, db_manager):
        """Test creating a scraping job"""
        db_manager.init_db()
        job = db_manager.create_job("https://example.com")

        assert job.id is not None
        assert job.url == "https://example.com"
        assert job.status == "pending"

    def test_update_job_status(self, db_manager):
        """Test updating job status"""
        db_manager.init_db()
        job = db_manager.create_job("https://example.com")
        db_manager.update_job_status(job.id, "running")

        updated_job = db_manager.get_job(job.id)
        assert updated_job.status == "running"

    def test_add_projects(self, db_manager):
        """Test adding projects to database"""
        db_manager.init_db()
        job = db_manager.create_job("https://example.com")

        projects = [
            {"name": "Project 1", "url": "https://github.com/project1"},
            {"name": "Project 2", "url": "https://github.com/project2"},
        ]

        count = db_manager.add_projects(job.id, projects)
        assert count == 2

        stored_projects = db_manager.get_projects_by_job(job.id)
        assert len(stored_projects) == 2

    def test_get_jobs(self, db_manager):
        """Test retrieving jobs"""
        db_manager.init_db()
        db_manager.create_job("https://example.com/1")
        db_manager.create_job("https://example.com/2")

        jobs = db_manager.get_all_jobs()
        assert len(jobs) == 2

"""Core scraping functionality"""

from selenium_scraper.core.scraper import GitHubProjectScraper
from selenium_scraper.core.database import DatabaseManager, ScrapingJob, Project

__all__ = ["GitHubProjectScraper", "DatabaseManager", "ScrapingJob", "Project"]

"""Core web scraper using Selenium with retry logic and proper error handling"""

import time
from typing import List, Optional, Dict, Any

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)

from selenium_scraper.config import settings
from selenium_scraper.logger import setup_logger

logger = setup_logger(__name__)


class GitHubProjectScraper:
    """Scraper for GitHub Collections projects"""

    def __init__(
        self,
        chromedriver_path: Optional[str] = None,
        headless: bool = False,
        incognito: bool = True,
    ):
        """
        Initialize the scraper with Selenium WebDriver

        Args:
            chromedriver_path: Path to chromedriver executable
            headless: Run browser in headless mode
            incognito: Run browser in incognito mode
        """
        self.chromedriver_path = chromedriver_path or settings.CHROMEDRIVER_PATH
        self.headless = headless or settings.HEADLESS
        self.incognito = incognito or settings.INCOGNITO
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None

    def _create_driver(self) -> webdriver.Chrome:
        """Create and configure Chrome WebDriver"""
        logger.info("Creating Chrome WebDriver...")

        options = webdriver.ChromeOptions()

        if self.headless:
            options.add_argument("--headless")
            logger.info("Running in headless mode")

        if self.incognito:
            options.add_argument("--incognito")
            logger.info("Running in incognito mode")

        # Performance and stability options
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument(f"--timeout={settings.TIMEOUT * 1000}")

        try:
            service = Service(executable_path=self.chromedriver_path)
            driver = webdriver.Chrome(service=service, options=options)
            driver.set_page_load_timeout(settings.PAGE_LOAD_TIMEOUT)
            driver.implicitly_wait(settings.IMPLICIT_WAIT)
            logger.info("Chrome WebDriver created successfully")
            return driver
        except Exception as e:
            logger.error(f"Failed to create WebDriver: {e}")
            raise

    def start(self) -> None:
        """Start the WebDriver"""
        if self.driver is None:
            self.driver = self._create_driver()
            self.wait = WebDriverWait(self.driver, settings.TIMEOUT)

    def stop(self) -> None:
        """Stop the WebDriver and close browser"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver stopped")
            except Exception as e:
                logger.warning(f"Error stopping WebDriver: {e}")
            finally:
                self.driver = None
                self.wait = None

    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()

    def scrape_collection(self, collection_url: str) -> List[Dict[str, str]]:
        """
        Scrape projects from a GitHub collection

        Args:
            collection_url: URL of the GitHub collection

        Returns:
            List of project dictionaries with 'name' and 'url' keys
        """
        if not self.driver or not self.wait:
            raise RuntimeError("WebDriver not initialized. Call start() first.")

        projects = []
        retry_count = 0

        while retry_count < settings.MAX_RETRIES:
            try:
                logger.info(f"Scraping collection: {collection_url}")
                self.driver.get(collection_url)

                # Wait for project elements to load
                logger.info("Waiting for project elements to load...")
                self.wait.until(
                    EC.presence_of_all_elements_located(
                        (By.XPATH, "//h1[@class='h3 lh-condensed']")
                    )
                )

                # Give page time to fully render
                time.sleep(2)

                # Extract all project elements
                project_elements = self.driver.find_elements(
                    By.XPATH, "//h1[@class='h3 lh-condensed']"
                )

                if not project_elements:
                    logger.warning("No project elements found")
                    return projects

                logger.info(f"Found {len(project_elements)} projects")

                # Extract project information
                for idx, element in enumerate(project_elements, 1):
                    try:
                        # Scroll into view to ensure visibility
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView(true);", element
                        )
                        time.sleep(0.5)

                        proj_name = element.text.strip()
                        if not proj_name:
                            logger.warning(f"Project {idx}: Empty name")
                            continue

                        try:
                            link_element = element.find_element(By.XPATH, ".//a")
                            proj_url = link_element.get_attribute("href")

                            if proj_url:
                                projects.append({"name": proj_name, "url": proj_url})
                                logger.info(f"Project {idx}: {proj_name} - {proj_url}")
                            else:
                                logger.warning(f"Project {idx}: No URL found for {proj_name}")
                        except NoSuchElementException:
                            logger.warning(f"Project {idx}: No link element found")

                    except StaleElementReferenceException:
                        logger.warning(f"Project {idx}: Stale element reference, skipping")
                    except Exception as e:
                        logger.error(f"Project {idx}: Error extracting data: {e}")

                logger.info(f"Successfully scraped {len(projects)} projects")
                return projects

            except TimeoutException:
                retry_count += 1
                logger.warning(f"Timeout loading page (attempt {retry_count}/{settings.MAX_RETRIES})")
                if retry_count < settings.MAX_RETRIES:
                    time.sleep(settings.RETRY_DELAY)
            except Exception as e:
                retry_count += 1
                logger.error(f"Error scraping collection (attempt {retry_count}/{settings.MAX_RETRIES}): {e}")
                if retry_count < settings.MAX_RETRIES:
                    time.sleep(settings.RETRY_DELAY)

        logger.error(f"Failed to scrape after {settings.MAX_RETRIES} attempts")
        return projects

    def scrape_multiple_collections(
        self, collection_urls: List[str]
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Scrape multiple GitHub collections

        Args:
            collection_urls: List of collection URLs

        Returns:
            Dictionary mapping URLs to lists of projects
        """
        results = {}
        for url in collection_urls:
            try:
                projects = self.scrape_collection(url)
                results[url] = projects
            except Exception as e:
                logger.error(f"Failed to scrape {url}: {e}")
                results[url] = []

        return results

"""CLI entry point for the scraper"""

import typer
from typing import Optional
from pathlib import Path

from selenium_scraper.core.scraper import GitHubProjectScraper
from selenium_scraper.core.database import DatabaseManager
from selenium_scraper.logger import setup_logger
import pandas as pd

logger = setup_logger(__name__)
app = typer.Typer()


@app.command()
def scrape(
    url: str = typer.Argument(..., help="GitHub collection URL to scrape"),
    output: Optional[Path] = typer.Option(None, help="Output CSV file path"),
    headless: bool = typer.Option(False, help="Run browser in headless mode"),
    incognito: bool = typer.Option(True, help="Run browser in incognito mode"),
):
    """Scrape a GitHub collection and save results"""
    try:
        logger.info(f"Starting scrape of {url}")

        # Create scraper and run
        with GitHubProjectScraper(headless=headless, incognito=incognito) as scraper:
            projects = scraper.scrape_collection(url)

        if not projects:
            logger.warning("No projects found")
            return

        logger.info(f"Found {len(projects)} projects")

        # Save to database
        db_manager = DatabaseManager()
        job = db_manager.create_job(url)
        db_manager.add_projects(job.id, projects)
        db_manager.update_job_status(job.id, "completed")

        # Save to CSV if requested
        if output:
            df = pd.DataFrame(projects)
            df.to_csv(output, index=False)
            logger.info(f"Results saved to {output}")
        else:
            # Print to console
            df = pd.DataFrame(projects)
            print(df.to_string())

        typer.echo(f"\n✅ Successfully scraped {len(projects)} projects")

    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(code=1)


@app.command()
def api(
    host: str = typer.Option("0.0.0.0", help="API host"),
    port: int = typer.Option(8000, help="API port"),
    reload: bool = typer.Option(True, help="Enable auto-reload"),
):
    """Start the FastAPI server"""
    import uvicorn

    logger.info(f"Starting API server on {host}:{port}")
    uvicorn.run(
        "selenium_scraper.api.app:app", host=host, port=port, reload=reload
    )


@app.command()
def ui():
    """Start the Streamlit dashboard"""
    import subprocess
    import sys

    logger.info("Starting Streamlit dashboard")
    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "frontend/dashboard.py"
    ])


@app.command()
def list_jobs():
    """List all scraping jobs"""
    db_manager = DatabaseManager()
    jobs = db_manager.get_all_jobs()

    if not jobs:
        typer.echo("No jobs found")
        return

    for job in jobs:
        projects = db_manager.get_projects_by_job(job.id)
        status_emoji = {
            "completed": "✅",
            "failed": "❌",
            "running": "⏳",
            "pending": "⏳",
        }.get(job.status, "❓")

        typer.echo(
            f"{status_emoji} Job {job.id}: {job.status} ({len(projects)} projects) - {job.url}"
        )


def main():
    """Main CLI entry point"""
    app()


if __name__ == "__main__":
    main()

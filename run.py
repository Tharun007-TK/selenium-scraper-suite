"""Main entry point for running the application"""

import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Selenium Web Scraper - Production Ready",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py api                    Start FastAPI server
  python run.py ui                     Start Streamlit dashboard
  python run.py scrape <url>           Scrape a single URL
  python run.py jobs                   List all scraping jobs
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # API command
    subparsers.add_parser("api", help="Start FastAPI server")

    # UI command
    subparsers.add_parser("ui", help="Start Streamlit dashboard")

    # Scrape command
    scrape_parser = subparsers.add_parser("scrape", help="Scrape a collection")
    scrape_parser.add_argument("url", help="GitHub collection URL")
    scrape_parser.add_argument("--output", "-o", help="Output CSV file")
    scrape_parser.add_argument("--headless", action="store_true", help="Run in headless mode")

    # Jobs command
    subparsers.add_parser("jobs", help="List all scraping jobs")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "api":
        import uvicorn
        from selenium_scraper.config import settings
        print(f"Starting FastAPI server on {settings.API_HOST}:{settings.API_PORT}")
        uvicorn.run(
            "selenium_scraper.api.app:app",
            host=settings.API_HOST,
            port=settings.API_PORT,
            reload=settings.API_RELOAD,
        )

    elif args.command == "ui":
        import subprocess
        print("Starting Streamlit dashboard...")
        subprocess.run([sys.executable, "-m", "streamlit", "run", "frontend/dashboard.py"])

    elif args.command == "scrape":
        from selenium_scraper.core.scraper import GitHubProjectScraper
        from selenium_scraper.core.database import DatabaseManager
        from selenium_scraper.logger import setup_logger
        import pandas as pd

        logger = setup_logger(__name__)

        try:
            print(f"Scraping: {args.url}")
            with GitHubProjectScraper(headless=args.headless) as scraper:
                projects = scraper.scrape_collection(args.url)

            if not projects:
                print("No projects found")
                return

            # Save to database
            db_manager = DatabaseManager()
            job = db_manager.create_job(args.url)
            db_manager.add_projects(job.id, projects)
            db_manager.update_job_status(job.id, "completed")

            print(f"✅ Successfully scraped {len(projects)} projects")

            # Save to CSV if requested
            if args.output:
                df = pd.DataFrame(projects)
                df.to_csv(args.output, index=False)
                print(f"Results saved to {args.output}")
            else:
                df = pd.DataFrame(projects)
                print("\n" + df.to_string())

        except Exception as e:
            logger.error(f"Error: {e}")
            print(f"❌ Error: {e}")
            sys.exit(1)

    elif args.command == "jobs":
        from selenium_scraper.core.database import DatabaseManager

        db_manager = DatabaseManager()
        jobs = db_manager.get_all_jobs()

        if not jobs:
            print("No jobs found")
            return

        print(f"\n{'ID':<5} {'Status':<12} {'URL':<50} {'Projects':<10}")
        print("-" * 80)
        for job in jobs:
            projects = db_manager.get_projects_by_job(job.id)
            print(
                f"{job.id:<5} {job.status:<12} {job.url[:47]:<50} {len(projects):<10}"
            )


if __name__ == "__main__":
    main()

"""Streamlit Dashboard for Selenium Scraper"""

import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime
from typing import List, Dict, Any
import time

# Page configuration
st.set_page_config(
    page_title="Selenium Scraper Dashboard",
    page_icon="🕷️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# API Configuration
API_BASE_URL = "http://localhost:8000/api"


class ScraperAPIClient:
    """Client for interacting with Scraper API"""

    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url

    def health_check(self) -> bool:
        """Check if API is running"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False

    def start_scraping(self, url: str, headless: bool = False, incognito: bool = True) -> Dict[str, Any]:
        """Start a scraping job"""
        try:
            response = requests.post(
                f"{self.base_url}/scrape",
                json={"url": url, "headless": headless, "incognito": incognito},
                timeout=30,
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def get_jobs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all jobs"""
        try:
            response = requests.get(f"{self.base_url}/jobs?limit={limit}", timeout=10)
            response.raise_for_status()
            return response.json()
        except:
            return []

    def get_job(self, job_id: int) -> Dict[str, Any]:
        """Get job details"""
        try:
            response = requests.get(f"{self.base_url}/jobs/{job_id}", timeout=10)
            response.raise_for_status()
            return response.json()
        except:
            return {}

    def get_job_projects(self, job_id: int) -> List[Dict[str, Any]]:
        """Get projects from a job"""
        try:
            response = requests.get(f"{self.base_url}/jobs/{job_id}/projects", timeout=10)
            response.raise_for_status()
            return response.json()
        except:
            return []


# Initialize client
client = ScraperAPIClient()

# Title and description
st.title("🕷️ Selenium Web Scraper Dashboard")
st.markdown("Production-ready GitHub web scraper with real-time monitoring")

# Check API health
if not client.health_check():
    st.error(
        """
        ⚠️ API is not running! 
        Please start the API with: `uvicorn selenium_scraper.api.app:app --reload`
        """
    )
    st.stop()

st.success("✅ API is connected and running")

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Settings")
    headless = st.checkbox("Headless Mode", value=False, help="Run browser without UI")
    incognito = st.checkbox("Incognito Mode", value=True, help="Run in private browsing")

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["🚀 Scraper", "📊 History", "📈 Analytics", "❓ About"])

# Tab 1: Scraper
with tab1:
    st.header("Start New Scraping Job")

    col1, col2 = st.columns([3, 1])

    with col1:
        collection_url = st.text_input(
            "GitHub Collection URL",
            value="https://github.com/collections/machine-learning",
            placeholder="https://github.com/collections/...",
            help="Enter the GitHub collections URL to scrape",
        )

    with col2:
        start_button = st.button("🔍 Start Scraping", use_container_width=True)

    if start_button:
        if not collection_url:
            st.error("Please enter a collection URL")
        elif "github.com" not in collection_url:
            st.error("Please enter a valid GitHub URL")
        else:
            with st.spinner("Starting scraping job..."):
                result = client.start_scraping(collection_url, headless=headless, incognito=incognito)

            if "error" in result:
                st.error(f"❌ Error: {result['error']}")
            else:
                job_id = result.get("job_id")
                status = result.get("status")
                message = result.get("message")

                st.success(f"✅ Job started successfully!")
                st.info(f"Job ID: **{job_id}** | Status: **{status}**")
                st.write(message)

                # Show job progress
                st.subheader("📍 Job Progress")
                progress_placeholder = st.empty()
                job_data = None

                for i in range(60):  # Check for up to 60 seconds
                    job_data = client.get_job(job_id)
                    status = job_data.get("status", "unknown")

                    if status == "completed":
                        projects = client.get_job_projects(job_id)
                        with progress_placeholder.container():
                            st.success(f"✅ Scraping completed!")
                            st.metric("Projects Found", len(projects))

                        # Display projects table
                        if projects:
                            st.subheader("Scraped Projects")
                            df = pd.DataFrame(projects)
                            df = df[["name", "url"]].copy()
                            df.columns = ["Project Name", "Project URL"]

                            st.dataframe(df, use_container_width=True, hide_index=True)

                            # Download options
                            col1, col2 = st.columns(2)
                            with col1:
                                csv = df.to_csv(index=False)
                                st.download_button(
                                    label="📥 Download CSV",
                                    data=csv,
                                    file_name=f"projects_{job_id}.csv",
                                    mime="text/csv",
                                )
                            with col2:
                                json_data = json.dumps(projects, indent=2)
                                st.download_button(
                                    label="📥 Download JSON",
                                    data=json_data,
                                    file_name=f"projects_{job_id}.json",
                                    mime="application/json",
                                )
                        break
                    elif status == "failed":
                        error_msg = job_data.get("error_message", "Unknown error")
                        with progress_placeholder.container():
                            st.error(f"❌ Scraping failed: {error_msg}")
                        break
                    else:
                        with progress_placeholder.container():
                            st.info(f"⏳ Status: {status}... (checking {i+1}/60)")
                        time.sleep(1)

# Tab 2: History
with tab2:
    st.header("Scraping Jobs History")

    jobs = client.get_jobs()

    if not jobs:
        st.info("No scraping jobs found")
    else:
        # Create DataFrame
        jobs_data = []
        for job in jobs:
            jobs_data.append(
                {
                    "Job ID": job.get("id"),
                    "URL": job.get("url"),
                    "Status": job.get("status"),
                    "Projects": job.get("project_count", 0),
                    "Created": job.get("created_at"),
                    "Completed": job.get("completed_at"),
                }
            )

        df_jobs = pd.DataFrame(jobs_data)

        # Filters
        col1, col2 = st.columns(2)
        with col1:
            status_filter = st.multiselect(
                "Filter by Status",
                options=["pending", "running", "completed", "failed"],
                default=["completed"],
            )
        with col2:
            if df_jobs[df_jobs["Status"].isin(status_filter)].empty:
                st.warning("No jobs match the selected filters")
            else:
                df_filtered = df_jobs[df_jobs["Status"].isin(status_filter)]
                st.dataframe(df_filtered, use_container_width=True, hide_index=True)

        # Detailed view
        st.subheader("Job Details")
        selected_job_id = st.selectbox("Select Job ID", options=df_jobs["Job ID"].tolist())

        if selected_job_id:
            job_detail = client.get_job(selected_job_id)
            projects = client.get_job_projects(selected_job_id)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Status", job_detail.get("status", "N/A"))
            with col2:
                st.metric("Projects Found", len(projects))
            with col3:
                st.metric("Job ID", job_detail.get("id"))
            with col4:
                created = job_detail.get("created_at", "N/A")
                st.metric("Created", created[:10] if created else "N/A")

            if projects:
                st.subheader("Projects Preview")
                df_projects = pd.DataFrame(projects)
                st.dataframe(df_projects[["name", "url"]], use_container_width=True, hide_index=True)

# Tab 3: Analytics
with tab3:
    st.header("📈 Analytics & Statistics")

    jobs = client.get_jobs()

    if jobs:
        # Statistics
        total_jobs = len(jobs)
        completed_jobs = len([j for j in jobs if j.get("status") == "completed"])
        failed_jobs = len([j for j in jobs if j.get("status") == "failed"])
        total_projects = sum(j.get("project_count", 0) for j in jobs)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Jobs", total_jobs)
        with col2:
            st.metric("Completed", completed_jobs)
        with col3:
            st.metric("Failed", failed_jobs)
        with col4:
            st.metric("Total Projects", total_projects)

        # Status distribution
        st.subheader("Job Status Distribution")
        status_counts = {}
        for job in jobs:
            status = job.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1

        col1, col2 = st.columns(2)
        with col1:
            import plotly.express as px

            fig = px.pie(
                values=list(status_counts.values()),
                names=list(status_counts.keys()),
                title="Job Status Distribution",
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Success rate
            success_rate = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0
            fig = px.gauge(
                value=success_rate,
                min_value=0,
                max_value=100,
                title="Success Rate",
                domain={"x": [0, 1], "y": [0, 1]},
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available for analytics")

# Tab 4: About
with tab4:
    st.header("About This Application")

    st.markdown(
        """
    ## Selenium Web Scraper Dashboard

    A production-ready web scraping application built with:
    - **Backend**: FastAPI with async support
    - **Frontend**: Streamlit for interactive UI
    - **Scraping**: Selenium WebDriver with retry logic
    - **Database**: SQLAlchemy with SQLite/PostgreSQL support

    ### Features
    ✅ Real-time scraping status monitoring
    ✅ Job history and detailed analytics
    ✅ Export results to CSV/JSON
    ✅ Headless and incognito mode support
    ✅ Automatic retry logic for failed scrapes
    ✅ Production-ready error handling

    ### Architecture
    - **API Server**: RESTful API with FastAPI
    - **Database**: Persistent storage for jobs and results
    - **Web Scraper**: Selenium with intelligent waits
    - **Dashboard**: Interactive Streamlit UI

    ### How to Use
    1. Enter a GitHub collection URL
    2. Configure optional settings (headless, incognito)
    3. Click "Start Scraping" to begin
    4. Monitor progress in real-time
    5. Download results as CSV or JSON

    ### Support
    For issues or questions, please check the documentation or open an issue on GitHub.
    """
    )

    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("[📖 Documentation](https://github.com)")
    with col2:
        st.markdown("[🐛 Report Issue](https://github.com)")
    with col3:
        st.markdown("[⭐ Star on GitHub](https://github.com)")

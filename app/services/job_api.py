
import logging
from typing import List, Dict, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

import logging
from typing import List, Dict
from jobspy import scrape_jobs
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobAPIConnector:
    def get_all_remote_jobs(self, limit: int = 20) -> List[Dict]:
        """
        Fetch jobs from LinkedIn, Indeed, Glassdoor for Bangladesh using JobSpy.
        Note: 'limit' is approximate as scraping yields variable results.
        """
        logger.info(f"Scraping jobs for Bangladesh (Limit: {limit})...")
        try:
            jobs_df = scrape_jobs(
                site_name=["linkedin", "indeed"],
                search_term="software engineer", # Default search
                location="Dhaka, Bangladesh",
                results_wanted=limit,
                hours_old=72,
                country_indeed='bangladesh'
            )
            
            logger.info(f"Scraped {len(jobs_df)} jobs.")
            return self._normalize_jobs(jobs_df)
        except Exception as e:
            logger.error(f"Error scraping jobs: {e}")
            return []

    def _normalize_jobs(self, jobs_df: pd.DataFrame) -> List[Dict]:
        """
        Convert JobSpy DataFrame to internal format.
        """
        normalized_jobs = []
        for _, row in jobs_df.iterrows():
            # JobSpy returns columns like: title, company, location, description, job_url, site
            normalized_jobs.append({
                "job_id": row.get("id") or row.get("job_url"), # Use URL as ID if ID missing
                "title": row.get("title"),
                "company": row.get("company"),
                "location": row.get("location"),
                "description_text": row.get("description") or "No description available.",
                "url": row.get("job_url"),
                "remote": "remote" in str(row.get("description")).lower(), # Simple heuristic
                "tags": [row.get("site")] # Store source site as tag
            })
        return normalized_jobs

if __name__ == "__main__":
    connector = JobAPIConnector()
    jobs = connector.get_all_remote_jobs(limit=5)
    for job in jobs:
        print(f"Found Job: {job['title']} at {job['company']} ({job['tags']})")

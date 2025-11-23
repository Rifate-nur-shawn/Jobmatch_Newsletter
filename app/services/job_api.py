import logging
import os
import pandas as pd
from typing import List, Dict, Optional
from jobspy import scrape_jobs

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobAPIConnector:
    def __init__(self):
        # JobSpy doesn't need an API key
        pass

    def search_jobs(self, queries: List[str], location: str = "Dhaka, Bangladesh", limit_per_query: int = 15) -> List[Dict]:
        """
        Fetch REAL jobs using JobSpy for multiple search queries.
        Aggregates results and removes duplicates.
        """
        all_jobs = []
        seen_urls = set()
        
        for query in queries:
            logger.info(f"Scraping jobs for query: '{query}' in '{location}'...")
            try:
                # Scrape jobs for this specific query
                jobs_df: pd.DataFrame = scrape_jobs(
                    site_name=["linkedin", "indeed", "glassdoor"],
                    search_term=query,
                    location=location,
                    results_wanted=limit_per_query,
                    hours_old=72,  # Last 3 days
                    country_urlpatterns={
                        "indeed": "https://bd.indeed.com",
                        "glassdoor": "https://www.glassdoor.com",
                    }
                )
                
                if not jobs_df.empty:
                    logger.info(f"Found {len(jobs_df)} jobs for '{query}'.")
                    jobs_list = jobs_df.to_dict(orient="records")
                    normalized = self._normalize_jobs(jobs_list)
                    
                    for job in normalized:
                        if job['url'] not in seen_urls:
                            seen_urls.add(job['url'])
                            all_jobs.append(job)
                else:
                    logger.info(f"No jobs found for '{query}'.")
                    
            except Exception as e:
                logger.error(f"Error scraping for '{query}': {e}")
                continue  # Continue to next query even if one fails
        
        logger.info(f"Total unique jobs fetched: {len(all_jobs)}")
        return all_jobs

    def _normalize_jobs(self, jobs_list: List[Dict]) -> List[Dict]:
        """
        Convert JobSpy result to internal format.
        """
        normalized_jobs = []
        for job in jobs_list:
            # JobSpy returns keys like 'title', 'company', 'job_url', 'location', 'description'
            
            # Handle potential missing keys safely
            title = job.get("title") or "Untitled Job"
            company = job.get("company") or "Unknown Company"
            location = job.get("location") or "Remote"
            description = job.get("description") or "No description available."
            url = job.get("job_url") or "#"
            job_id = job.get("id") or url  # Use URL as ID if ID is missing
            
            # Infer remote status
            is_remote = "remote" in location.lower() or "remote" in title.lower()
            
            normalized_jobs.append({
                "job_id": str(job_id),
                "title": title,
                "company": company,
                "location": location,
                "description_text": description,
                "url": url,
                "remote": is_remote,
                "tags": [job.get("site", "")]  # Use site (e.g. linkedin) as a tag
            })
        return normalized_jobs

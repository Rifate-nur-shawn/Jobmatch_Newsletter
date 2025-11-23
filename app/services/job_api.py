import logging
import os
import requests
from typing import List, Dict, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobAPIConnector:
    def __init__(self):
        self.api_key = os.getenv("RAPIDAPI_KEY")
        self.api_host = "jsearch.p.rapidapi.com"
        self.base_url = "https://jsearch.p.rapidapi.com/search"

    def get_all_remote_jobs(self, limit: int = 20) -> List[Dict]:
        """
        Fetch jobs from JSearch API (aggregates LinkedIn, Indeed, etc.).
        """
        if not self.api_key:
            logger.error("RAPIDAPI_KEY not found in environment variables.")
            return []

        logger.info(f"Fetching jobs via JSearch API (Limit: {limit})...")
        
        # JSearch pagination is by page, usually 10 results per page.
        # We'll fetch 1 page for now to keep it simple and cheap.
        querystring = {
            "query": "Software Engineer in Dhaka, Bangladesh",
            "page": "1",
            "num_pages": "1", 
            "date_posted": "week"
        }

        headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host
        }

        try:
            response = requests.get(self.base_url, headers=headers, params=querystring)
            response.raise_for_status()
            data = response.json()
            
            jobs_list = data.get("data", [])
            logger.info(f"Fetched {len(jobs_list)} jobs from API.")
            
            return self._normalize_jobs(jobs_list)

        except requests.exceptions.RequestException as e:
            logger.error(f"API Request Error: {e}")
            if response is not None:
                 logger.error(f"Response: {response.text}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching jobs: {e}")
            return []

    def _normalize_jobs(self, jobs_list: List[Dict]) -> List[Dict]:
        """
        Convert JSearch JSON response to internal format.
        """
        normalized_jobs = []
        for job in jobs_list:
            normalized_jobs.append({
                "job_id": job.get("job_id"),
                "title": job.get("job_title"),
                "company": job.get("employer_name"),
                "location": f"{job.get('job_city', '')}, {job.get('job_country', '')}".strip(", "),
                "description_text": job.get("job_description") or "No description available.",
                "url": job.get("job_apply_link"),
                "remote": job.get("job_is_remote") is True,
                "tags": [job.get("job_publisher")] if job.get("job_publisher") else []
            })
        return normalized_jobs

if __name__ == "__main__":
    # Simple test if run directly
    from dotenv import load_dotenv
    load_dotenv()
    
    connector = JobAPIConnector()
    if not connector.api_key:
        print("Please set RAPIDAPI_KEY in .env to test.")
    else:
        jobs = connector.get_all_remote_jobs(limit=5)
        for job in jobs:
            print(f"Found Job: {job['title']} at {job['company']}")

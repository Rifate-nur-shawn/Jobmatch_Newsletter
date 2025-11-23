from app.services.job_api import JobAPIConnector
import logging

# Enable logging to see JobSpy output
logging.basicConfig(level=logging.INFO)

def test_jobspy():
    print("--- Testing JobSpy Integration ---")
    connector = JobAPIConnector()
    
    # Fetch a small number of jobs to test
    jobs = connector.get_all_remote_jobs(limit=5)
    
    print(f"\nFetched {len(jobs)} jobs.")
    
    for job in jobs:
        print(f"\nTitle: {job['title']}")
        print(f"Company: {job['company']}")
        print(f"Location: {job['location']}")
        print(f"URL: {job['url']}")
        print("-" * 30)

if __name__ == "__main__":
    test_jobspy()

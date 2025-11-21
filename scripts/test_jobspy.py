from jobspy import scrape_jobs
import pandas as pd

jobs = scrape_jobs(
    site_name=["linkedin", "indeed", "glassdoor"],
    search_term="software engineer",
    location="Dhaka, Bangladesh",
    results_wanted=5,
    hours_old=72,
    country_indeed='bangladesh'  # Indeed uses subdomain for countries
)
print(f"Found {len(jobs)} jobs")
print(jobs.head())

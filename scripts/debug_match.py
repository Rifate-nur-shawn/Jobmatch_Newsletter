import os
import sys
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import JobListing
from app.core.cv_parser import CVParser
from app.core.matcher import SkillExtractor, Matcher

def debug_cv_matching(cv_path):
    print(f"--- Debugging {cv_path} ---")
    
    # 1. Parse CV
    if not os.path.exists(cv_path):
        print(f"Error: File not found at {cv_path}")
        return

    try:
        cv_text = CVParser.parse_cv(cv_path)
        print(f"\n[Parsed Text Preview (first 500 chars)]:\n{cv_text[:500]}...")
    except Exception as e:
        print(f"Error parsing CV: {e}")
        return

    # 2. Extract Skills
    skills = SkillExtractor.extract_skills(cv_text)
    print(f"\n[Extracted Skills]: {skills}")

    # 3. Populate Database with Mock Jobs (Simulate App Logic)
    from app.services.job_api import JobAPIConnector
    connector = JobAPIConnector()
    new_jobs = connector.get_all_remote_jobs(limit=10)
    
    db: Session = SessionLocal()
    for job_data in new_jobs:
        exists = db.query(JobListing).filter(JobListing.job_id == job_data['job_id']).first()
        if not exists:
            job = JobListing(
                job_id=job_data['job_id'],
                title=job_data['title'],
                company=job_data['company'],
                location=job_data['location'],
                description_text=job_data['description_text'],
                url=job_data['url'],
                remote=job_data['remote'],
                skills_raw=str(job_data['tags'])
            )
            db.add(job)
    db.commit()

    # 4. Check Database Jobs
    jobs = db.query(JobListing).all()
    print(f"\n[Total Jobs in DB]: {len(jobs)}")
    
    if not jobs:
        print("Warning: No jobs in database! Run the app to fetch jobs.")
        return

    # 5. Test Matching
    matcher = Matcher()
    jobs_dicts = [
        {
            "id": j.id,
            "title": j.title,
            "description_text": j.description_text,
            "company": j.company,
            "url": j.url
        } for j in jobs
    ]
    
    # Simulate the matching logic from main.py
    combined_text = f"{skills} {cv_text}"
    matches = matcher.match_jobs(combined_text, jobs_dicts, top_n=5)
    
    print(f"\n[Top Matches]:")
    for match in matches:
        print(f"- {match[0]['title']} ({match[0]['company']}): Score {match[1]}")

if __name__ == "__main__":
    debug_cv_matching("frontend_cv.docx")

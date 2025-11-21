import sys
import os
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal, engine
from app.db.models import User, UserProfile, JobListing, Base
from app.services.job_api import JobAPIConnector
from app.core.matcher import Matcher
from app.services.email_service import EmailService

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_daily_match():
    logger.info("Starting Daily Match Process...")
    db = SessionLocal()
    
    try:
        # 1. Fetch New Jobs
        logger.info("Fetching new jobs...")
        connector = JobAPIConnector()
        new_jobs = connector.get_all_remote_jobs(limit=20) # Limit for MVP
        
        # Track job IDs added in this session to avoid duplicates within the batch
        added_job_ids = set()
        
        added_count = 0
        for job_data in new_jobs:
            job_id = job_data['job_id']
            
            # Check if already in DB
            exists = db.query(JobListing).filter(JobListing.job_id == job_id).first()
            
            # Check if already added in this batch
            if not exists and job_id not in added_job_ids:
                job = JobListing(
                    job_id=job_id,
                    title=job_data['title'],
                    company=job_data['company'],
                    location=job_data['location'],
                    description_text=job_data['description_text'],
                    url=job_data['url'],
                    remote=job_data['remote'],
                    skills_raw=str(job_data['tags'])
                )
                db.add(job)
                added_job_ids.add(job_id)
                added_count += 1
        db.commit()
        logger.info(f"Added {added_count} new jobs.")

        # 2. Process Users
        users = db.query(User).filter(User.is_subscribed == True).all()
        matcher = Matcher()
        
        # Get all recent jobs (e.g., last 7 days) - for MVP just get all
        # In prod, filter by created_at
        available_jobs = db.query(JobListing).all()
        jobs_dicts = [
            {
                "id": j.id,
                "title": j.title,
                "description_text": j.description_text,
                "company": j.company,
                "url": j.url
            } for j in available_jobs
        ]
        
        logger.info(f"Matching against {len(jobs_dicts)} available jobs.")

        for user in users:
            if not user.profile or not user.profile.skills_json:
                logger.warning(f"Skipping user {user.email}: No profile/skills.")
                continue
                
            # 3. Match & Score
            # Construct a "CV text" from skills and experience for matching
            # In a real app, we'd use the full text or embeddings
            cv_text = f"{user.profile.skills_json} {user.profile.experience_text}"
            
            ranked_jobs = matcher.match_jobs(cv_text, jobs_dicts)
            top_5 = ranked_jobs[:5]
            
            # 4. Generate & Send Email
            logger.info(f"--- Sending Email to {user.email} ---")
            
            # Convert matches to list of dicts for template
            matches_for_email = []
            for job, score in top_5:
                matches_for_email.append({
                    "title": job['title'],
                    "company": job['company'],
                    "description_text": job['description_text'],
                    "url": job['url'],
                    "score": score
                })
            
            email_service = EmailService()
            if matches_for_email:
                email_service.send_job_matches(user.email, matches_for_email)
            else:
                logger.info("No matches found, skipping email.")
            
            logger.info("-----------------------------")
            
    except Exception as e:
        logger.error(f"Error in daily match: {e}")
    finally:
        db.close()
        logger.info("Daily Match Process Completed.")

if __name__ == "__main__":
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    run_daily_match()

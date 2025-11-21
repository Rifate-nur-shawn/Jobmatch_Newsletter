import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.db.models import User, JobListing
from app.core.matcher import Matcher

def show_matches(email):
    db = SessionLocal()
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        print(f"User {email} not found.")
        return

    print(f"Finding matches for: {email}")
    
    # Get jobs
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
    
    # Match
    matcher = Matcher()
    cv_text = f"{user.profile.skills_json} {user.profile.experience_text}"
    ranked_jobs = matcher.match_jobs(cv_text, jobs_dicts)
    top_5 = ranked_jobs[:5]
    
    print("\nTop 5 Matches:")
    for job, score in top_5:
        print(f"- [{int(score*100)}%] {job['title']} at {job['company']}")
        print(f"  Link: {job['url']}")
        print(f"  Snippet: {job['description_text'][:100]}...")
        print()

if __name__ == "__main__":
    show_matches("rnshawn99@gmail.com")

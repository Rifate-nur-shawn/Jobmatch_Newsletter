from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from sqlalchemy.orm import Session
import shutil
import os
import uuid

from app.db.database import engine, Base, get_db
from app.db.models import User, UserProfile, JobListing
from app.core.cv_parser import CVParser
from app.core.matcher import SkillExtractor, Matcher
from app.services.job_api import JobAPIConnector
from app.api import auth
from app.api.auth import get_current_user
from fastapi.responses import RedirectResponse

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="JobMatch Newsletter")

app.include_router(auth.router, prefix="/auth", tags=["auth"])

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
def read_root(request: Request, user: User = Depends(get_current_user)):
    if not user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("index.html", {"request": request, "user": user})

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/signup")
def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.post("/upload")
async def upload_cv(
    email: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 0. Security Check: Ensure email matches logged-in user
    if email != current_user.email:
        raise HTTPException(status_code=403, detail="You can only upload CVs for your own email address.")

    # 1. Save file temporarily
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ['.pdf', '.docx']:
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF and DOCX are allowed.")

    temp_filename = f"temp_{uuid.uuid4()}{file_ext}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # 2. Parse CV
        cv_text = CVParser.parse_cv(temp_filename)
        
        # 3. Extract Skills
        skills = SkillExtractor.extract_skills(cv_text)
        
        # 4. Create User & Profile (User already exists due to auth, just ensure profile)
        # Update/Create Profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        if not profile:
            profile = UserProfile(user_id=current_user.id)
        
        profile.experience_text = cv_text
        profile.skills_json = str(skills) # Simple string storage for MVP
        db.add(profile)
        db.commit()
        
        # 5. Run Immediate Match (for Real-Time Feedback)
        # Fetch fresh jobs first (optional, but good for "real-time")
        connector = JobAPIConnector()
        new_jobs = connector.get_all_remote_jobs(limit=10)
        
        # Save new jobs to DB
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

        # Match
        matcher = Matcher()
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
        
        cv_text = f"{skills} {cv_text}"
        matches = matcher.match_jobs(cv_text, jobs_dicts, top_n=50)
        top_matches = [{"title": j[0]['title'], "company": j[0]['company'], "url": j[0]['url'], "score": j[1]} for j in matches]
        
        # 6. Send Immediate Email
        # Convert to format expected by EmailService
        matches_for_email = []
        for j in matches[:5]: # Top 5 for email
            matches_for_email.append({
                "title": j[0]['title'],
                "company": j[0]['company'],
                "description_text": j[0]['description_text'],
                "url": j[0]['url'],
                "score": j[1]
            })
            
        from app.services.email_service import EmailService
        email_service = EmailService()
        # Run in background in real app, but here we do it inline for MVP simplicity
        email_service.send_job_matches(email, matches_for_email)

        return {
            "status": "success", 
            "message": "CV uploaded successfully! We've sent your top matches to your email.", 
            "skills_found": skills,
            "matches": top_matches
        }

    except Exception as e:
        print(f"Error processing CV: {e}") # Log the error
        raise HTTPException(status_code=500, detail=f"An error occurred while processing your CV: {str(e)}")
    finally:
        # Cleanup
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

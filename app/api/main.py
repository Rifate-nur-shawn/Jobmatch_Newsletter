from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from sqlalchemy.orm import Session
import shutil
import os
import uuid
import logging
from dotenv import load_dotenv

# Load environment variables FIRST
load_dotenv()

from app.db.database import engine, Base, get_db
from app.db.models import User, UserProfile, JobListing
from app.core.cv_parser import CVParser
from app.core.matcher import SkillExtractor, Matcher
from app.services.job_api import JobAPIConnector
from app.services.gemini_service import GeminiService
from app.api import auth
from app.api.auth import get_current_user
from fastapi.responses import RedirectResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="JobMatch Newsletter")

app.include_router(auth.router, prefix="/auth", tags=["auth"])

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize services
cv_parser = CVParser()
job_api = JobAPIConnector()
matcher = Matcher()
gemini_service = GeminiService()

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
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    email: str = Form(...),
    current_user: User = Depends(get_current_user)
):
    # Validate email matches logged-in user
    if email != current_user.email:
        raise HTTPException(status_code=403, detail="Email does not match logged-in user.")

    if not file.filename.endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload PDF or DOCX.")

    # Save file temporarily
    file_location = f"temp_{file.filename}"
    with open(file_location, "wb+") as file_object:
        file_object.write(await file.read()) # Use await file.read() for async file operations

    try:
        # 1. Parse CV
        cv_text = CVParser.parse_cv(file_location)
        
        # 2. Analyze with Gemini
        analysis = gemini_service.analyze_cv(cv_text)
        search_queries = analysis.get("search_queries", ["Software Engineer"])
        recommended_titles = analysis.get("recommended_job_titles", [])
        
        logger.info(f"Gemini suggested queries: {search_queries}")

        # 3. Fetch Real Jobs based on Gemini's suggestions (at least 20-30 jobs)
        # With 3 queries × 15 jobs each = 45 potential jobs (after deduplication ~20-30)
        jobs = job_api.search_jobs(queries=search_queries, limit_per_query=15)
        
        # 4. Save new jobs to DB (optional, for caching)
        db_session = next(get_db())
        for job_data in jobs:
            exists = db_session.query(JobListing).filter(JobListing.job_id == job_data['job_id']).first()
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
                db_session.add(job)
        db_session.commit()

        # 5. Match - rank jobs against CV
        matched_tuples = matcher.match_jobs(cv_text, jobs, top_n=100)
        
        # Convert tuples (job_dict, score) to dicts with score included
        matches = []
        for job_dict, score in matched_tuples:
            match = job_dict.copy()
            match['score'] = score
            matches.append(match)
        
        # 6. Send Immediate Email (Background Task)
        # Convert to format expected by EmailService
        matches_for_email = matches[:10]  # Top 10 for email
            
        from app.services.email_service import EmailService
        email_service = EmailService()
        
        # Use BackgroundTasks for non-blocking email sending
        background_tasks.add_task(email_service.send_job_matches, email, matches_for_email)

        return {
            "status": "success", 
            "message": f"CV analyzed! We found {len(matches)} jobs matching your profile as a {analysis.get('seniority_level', '')} {recommended_titles[0] if recommended_titles else 'Developer'}.",
            "analysis": analysis,
            "matches": matches # Frontend will handle pagination
        }

    except Exception as e:
        import traceback
        with open("debug_error.log", "w") as f:
            f.write(traceback.format_exc())
        logger.error(f"Error processing upload: {e}")
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
    finally:
        # Cleanup
        if os.path.exists(file_location):
            os.remove(file_location)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

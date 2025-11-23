from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from sqlalchemy.orm import Session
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
from app.services.email_service import EmailService
from app.api import auth
from app.api.auth import get_current_user
from app.config import config
from fastapi.responses import RedirectResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="JobMatch Newsletter", version="1.0.0")

app.include_router(auth.router, prefix="/auth", tags=["auth"])

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize services
cv_parser = CVParser()
job_api = JobAPIConnector()
matcher = Matcher()
gemini_service = GeminiService()
email_service = EmailService()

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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate email matches logged-in user
    if email != current_user.email:
        raise HTTPException(status_code=403, detail="Email does not match logged-in user.")

    if not file.filename.endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload PDF or DOCX.")

    # Validate file size (max 10MB)
    file_content = await file.read()
    file_size_mb = len(file_content) / (1024 * 1024)
    if file_size_mb > config.MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400, 
            detail=f"File too large. Maximum size is {config.MAX_FILE_SIZE_MB}MB."
        )

    # Save file to temp directory with unique name
    temp_filename = f"cv_{uuid.uuid4()}_{file.filename}"
    file_location = os.path.join(config.TEMP_DIR, temp_filename)
    
    try:
        with open(file_location, "wb") as f:
            f.write(file_content)

        # 1. Parse CV
        cv_text = CVParser.parse_cv(file_location)
        
        # 2. Analyze with Gemini
        analysis = gemini_service.analyze_cv(cv_text)
        search_queries = analysis.get("search_queries", ["Software Engineer"])
        recommended_titles = analysis.get("recommended_job_titles", [])
        
        logger.info(f"Gemini suggested queries: {search_queries}")

        # 3. Fetch Real Jobs based on Gemini's suggestions
        jobs = job_api.search_jobs(
            queries=search_queries, 
            location=config.DEFAULT_LOCATION,
            limit_per_query=config.JOBS_PER_QUERY
        )
        
        # 4. Save new jobs to DB (with proper session management)
        for job_data in jobs:
            try:
                exists = db.query(JobListing).filter(
                    JobListing.job_id == job_data['job_id']
                ).first()
                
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
            except Exception as e:
                logger.error(f"Error saving job {job_data.get('job_id')}: {e}")
                continue
        
        db.commit()

        # 5. Match - rank jobs against CV
        matched_tuples = matcher.match_jobs(cv_text, jobs, top_n=config.MAX_MATCHES)
        
        # Convert tuples (job_dict, score) to dicts with score included
        matches = []
        for job_dict, score in matched_tuples:
            match = job_dict.copy()
            match['score'] = score
            matches.append(match)
        
        # 6. Send Immediate Email (Background Task)
        matches_for_email = matches[:10]  # Top 10 for email
        background_tasks.add_task(email_service.send_job_matches, email, matches_for_email)

        return {
            "status": "success", 
            "message": f"CV analyzed! We found {len(matches)} jobs matching your profile as a {analysis.get('seniority_level', '')} {recommended_titles[0] if recommended_titles else 'Developer'}.",
            "analysis": analysis,
            "matches": matches
        }

    except Exception as e:
        logger.exception(f"Error processing upload: {e}")
        raise HTTPException(status_code=500, detail="An error occurred while processing your CV. Please try again.")
    
    finally:
        # Cleanup temp file
        if os.path.exists(file_location):
            try:
                os.remove(file_location)
            except Exception as e:
                logger.error(f"Error removing temp file {file_location}: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

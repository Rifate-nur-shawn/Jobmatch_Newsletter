import google.generativeai as genai
import os
import json
import logging
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            logger.error("GEMINI_API_KEY not found in environment variables.")
            raise ValueError("GEMINI_API_KEY is missing.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.0-flash')

    def analyze_cv(self, cv_text: str) -> Dict[str, Any]:
        """
        Analyzes the CV text using Gemini to extract skills, seniority, and recommended job titles.
        Returns a structured dictionary.
        """
        logger.info("Sending CV to Gemini for analysis...")
        
        prompt = f"""
        You are an expert technical recruiter and career coach with 15 years of experience.
        Analyze the following CV text and extract key information to help find the best job matches.
        
        CV TEXT:
        {cv_text[:10000]}  # Truncate to avoid token limits if necessary
        
        Please provide the output in strict JSON format with the following structure:
        {{
            "candidate_name": "Name inferred from CV",
            "seniority_level": "Junior, Mid-Level, Senior, Lead, or Principal",
            "primary_skills": ["Skill1", "Skill2", "Skill3", "Skill4", "Skill5"],
            "recommended_job_titles": ["Title1", "Title2", "Title3", "Title4", "Title5"],
            "search_queries": ["Query1", "Query2", "Query3", "Query4", "Query5", "Query6", "Query7"]
        }}
        
        Guidelines:
        - "recommended_job_titles": 5 specific titles the candidate is qualified for (e.g., "Senior Backend Engineer", "Python Developer").
        - "search_queries": 5-7 optimized, DIVERSE search strings for job boards. Mix broad and specific terms.
          Examples: "Senior Python Developer", "Backend Engineer Django", "Python AWS remote", "Full Stack Python", "Software Engineer Python Bangladesh"
        - Be realistic about seniority based on years of experience found in the text.
        - Return ONLY the JSON string, no markdown formatting.
        """

        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean up potential markdown code blocks if Gemini includes them
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            data = json.loads(response_text)
            logger.info(f"Gemini analysis complete. Found titles: {data.get('recommended_job_titles')}")
            return data
            
        except Exception as e:
            logger.error(f"Error analyzing CV with Gemini: {e}")
            # Fallback structure with more queries
            return {
                "candidate_name": "Unknown",
                "seniority_level": "Mid-Level",
                "primary_skills": [],
                "recommended_job_titles": ["Software Engineer", "Developer", "Backend Engineer"],
                "search_queries": [
                    "Software Engineer", 
                    "Backend Developer", 
                    "Full Stack Developer",
                    "Python Developer",
                    "Software Engineer Bangladesh"
                ]
            }

import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple
import logging

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

logger = logging.getLogger(__name__)

class SkillExtractor:
    @staticmethod
    def extract_skills(text: str) -> List[str]:
        """
        Extracts skills using spaCy NER and rule-based matching.
        For MVP, we'll use a simple approach: extract nouns and known tech keywords.
        """
        doc = nlp(text)
        skills = []
        
        # 1. Extract specific entities (ORG, PRODUCT, LANGUAGE)
        for ent in doc.ents:
            if ent.label_ in ["ORG", "PRODUCT", "LANGUAGE"]:
                skills.append(ent.text.lower())
        
        # 2. Extract Noun Chunks (often technical terms)
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) <= 3: # Limit to short phrases
                skills.append(chunk.text.lower())
                
        return list(set(skills))

class Matcher:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')

    def calculate_match_score(self, cv_text: str, job_description: str) -> float:
        """
        Calculates cosine similarity between CV and Job Description.
        """
        try:
            tfidf_matrix = self.vectorizer.fit_transform([cv_text, job_description])
            score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(score)
        except ValueError:
            # Handle empty vocabulary or other issues
            return 0.0

    def match_jobs(self, cv_text: str, jobs: List[Dict], top_n: int = 50) -> List[Tuple[Dict, float]]:
        """
        Ranks a list of jobs based on similarity to the CV and returns top N.
        """
        ranked_jobs = []
        for job in jobs:
            # Combine title and description for better matching
            job_text = f"{job['title']} {job['description_text']}"
            score = self.calculate_match_score(cv_text, job_text)
            ranked_jobs.append((job, score))
        
        # Sort by score descending
        ranked_jobs.sort(key=lambda x: x[1], reverse=True)
        return ranked_jobs[:top_n]

if __name__ == "__main__":
    # Simple test
    cv = "I am a Python developer with experience in FastAPI and SQL."
    job1 = {"title": "Python Developer", "description_text": "We need a Python expert with SQL knowledge."}
    job2 = {"title": "Chef", "description_text": "Cooking food in a kitchen."}
    
    matcher = Matcher()
    print(f"Match Job 1: {matcher.calculate_match_score(cv, job1['title'] + ' ' + job1['description_text'])}")
    print(f"Match Job 2: {matcher.calculate_match_score(cv, job2['title'] + ' ' + job2['description_text'])}")

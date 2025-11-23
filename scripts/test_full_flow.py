import requests
import os

# Configuration
BASE_URL = "http://0.0.0.0:8000"
EMAIL = "test@example.com"
PASSWORD = "password"
CV_PATH = "dummy_cv.docx"

def test_flow():
    session = requests.Session()
    
    # 1. Login
    print(f"Logging in as {EMAIL}...")
    # 1. Login
    print(f"Logging in as {EMAIL}...")
    login_data = {"email": EMAIL, "password": PASSWORD}
    response = session.post(f"{BASE_URL}/auth/login", json=login_data)
    
    if response.status_code != 200:
        print(f"Login failed: {response.status_code} - {response.text}")
        return
    print("Login successful.")
    
    # 2. Upload CV
    if not os.path.exists(CV_PATH):
        # Create a dummy docx if not exists
        from docx import Document
        doc = Document()
        doc.add_paragraph("Experienced Senior Python Developer with 10 years of experience in Django, FastAPI, and AWS.")
        doc.save(CV_PATH)
        print(f"Created dummy CV at {CV_PATH}")

    print("Uploading CV...")
    with open(CV_PATH, "rb") as f:
        files = {"file": (CV_PATH, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        data = {"email": EMAIL}
        response = session.post(f"{BASE_URL}/upload", files=files, data=data)
        
    if response.status_code == 200:
        print("Upload successful!")
        print("Response JSON:")
        print(response.json())
    else:
        print(f"Upload failed: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    test_flow()

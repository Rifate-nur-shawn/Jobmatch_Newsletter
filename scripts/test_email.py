#!/usr/bin/env python3
"""
Test script to verify email sending functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app.services.email_service import EmailService

# Test email
email_service = EmailService()

test_matches = [
    {
        "title": "Senior Python Developer",
        "company": "Test Company",
        "description_text": "Great job opportunity",
        "url": "https://linkedin.com/jobs/test",
        "score": 0.95
    },
    {
        "title": "Backend Engineer",
        "company": "Another Company",
        "description_text": "Another great opportunity",
        "url": "https://linkedin.com/jobs/test2",
        "score": 0.85
    }
]

print("Testing email service...")
print(f"SMTP User: {email_service.smtp_user}")
print(f"SMTP Server: {email_service.smtp_server}:{email_service.smtp_port}")
print(f"Sender Email: {email_service.sender_email}")

# Send to actual user email
result = email_service.send_job_matches("rnshawn99@gmail.com", test_matches)
print(f"\nEmail send result: {result}")
if result:
    print("✅ Email sent successfully! Check your inbox at rnshawn99@gmail.com")
else:
    print("❌ Email failed to send")

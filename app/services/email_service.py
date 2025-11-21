import os
import logging
from typing import List, Dict
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from jinja2 import Environment, FileSystemLoader, select_autoescape

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self, template_dir: str = "templates"):
        # SendGrid Config
        self.sg_api_key = os.environ.get('SENDGRID_API_KEY')
        
        # SMTP Config (Fallback/Alternative)
        self.smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.environ.get('SMTP_PORT', 587))
        self.smtp_user = os.environ.get('SMTP_USER')
        self.smtp_password = os.environ.get('SMTP_PASSWORD')
        
        self.sender_email = os.environ.get('SENDER_EMAIL', 'noreply@jobmatch.com')
        
        # Setup Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        if not self.sg_api_key and not self.smtp_user:
            logger.warning("No Email Credentials found (SendGrid or SMTP). Email sending will be mocked.")

    def send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """
        Sends an email using SendGrid (priority) or SMTP (fallback).
        """
        # 1. Try SendGrid
        if self.sg_api_key:
            return self._send_via_sendgrid(to_email, subject, html_content)
        
        # 2. Try SMTP
        if self.smtp_user and self.smtp_password:
            return self._send_via_smtp(to_email, subject, html_content)

        # 3. Mock
        logger.info(f"[MOCK EMAIL] To: {to_email} | Subject: {subject}")
        return True

    def _send_via_sendgrid(self, to_email: str, subject: str, html_content: str) -> bool:
        message = Mail(
            from_email=self.sender_email,
            to_emails=to_email,
            subject=subject,
            html_content=html_content
        )
        try:
            sg = SendGridAPIClient(self.sg_api_key)
            response = sg.send(message)
            logger.info(f"Email sent via SendGrid to {to_email}. Status: {response.status_code}")
            return response.status_code in [200, 201, 202]
        except Exception as e:
            logger.error(f"SendGrid Error: {str(e)}")
            return False

    def _send_via_smtp(self, to_email: str, subject: str, html_content: str) -> bool:
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(html_content, 'html'))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent via SMTP to {to_email}")
            return True
        except Exception as e:
            logger.error(f"SMTP Error: {str(e)}")
            return False

    def send_job_matches(self, user_email: str, matches: List[Dict]) -> bool:
        """
        Generates the HTML content from template and sends the email.
        """
        try:
            template = self.env.get_template("job_match_email.html")
            html_content = template.render(
                user_email=user_email,
                matches=matches,
                match_count=len(matches)
            )
            
            subject = f"Your Daily Job Matches ({len(matches)} New Jobs)"
            return self.send_email(user_email, subject, html_content)
        except Exception as e:
            logger.error(f"Error preparing email for {user_email}: {e}")
            return False

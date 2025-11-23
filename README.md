# JobMatch Newsletter

AI-powered job matching platform that analyzes CVs using Google Gemini AI and finds relevant jobs from LinkedIn, Indeed, and Glassdoor.

## Features

- 🤖 **AI-Powered CV Analysis**: Uses Google Gemini AI to understand candidate skills and experience
- 🎯 **Smart Job Matching**: Generates targeted search queries based on CV analysis
- 📧 **Automated Email Notifications**: Sends top job matches directly to your inbox
- 🔐 **Secure Authentication**: JWT-based user authentication with bcrypt password hashing
- 🌐 **Multi-Source Scraping**: Fetches real jobs from LinkedIn, Indeed, and Glassdoor
- 📊 **Intelligent Ranking**: Matches jobs to your profile with similarity scores

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL / SQLite
- **AI**: Google Gemini 2.0 Flash
- **Job Scraping**: JobSpy
- **Authentication**: JWT + bcrypt
- **Email**: SMTP (Gmail)
- **Frontend**: HTML, CSS, JavaScript

## Installation

### Prerequisites

- Python 3.12+
- Docker (for PostgreSQL)
- Gmail account with App Password (for email)
- Google Gemini API key

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Rifate-nur-shawn/Jobmatch_Newsletter.git
   cd Jobmatch_Newsletter
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys and credentials
   ```

5. **Start PostgreSQL (optional)**
   ```bash
   make db
   ```

6. **Run the application**
   ```bash
   make run
   ```

The application will be available at `http://localhost:8000`

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | ✅ | Secret key for JWT tokens |
| `GEMINI_API_KEY` | ✅ | Google Gemini API key |
| `SMTP_USER` | ✅ | Gmail address for sending emails |
| `SMTP_PASSWORD` | ✅ | Gmail App Password |
| `SENDER_EMAIL` | ✅ | Email address to send from |
| `DATABASE_URL` | ❌ | PostgreSQL connection string (defaults to SQLite) |
| `MAX_FILE_SIZE_MB` | ❌ | Maximum CV file size (default: 10) |
| `JOBS_PER_QUERY` | ❌ | Jobs to fetch per search query (default: 15) |

See `.env.example` for all available options.

## Usage

1. **Sign Up**: Create an account at `/signup`
2. **Login**: Access the platform at `/login`
3. **Upload CV**: Upload your PDF or DOCX resume
4. **Get Matches**: AI analyzes your CV and finds 20+ relevant jobs
5. **Receive Email**: Top 10 matches sent to your inbox automatically

## Project Structure

```
JobMatch_Newsletter/
├── app/
│   ├── api/           # API endpoints
│   ├── core/          # CV parsing, matching logic
│   ├── db/            # Database models
│   └── services/      # External services (Gemini, Email, JobSpy)
├── static/            # CSS, images
├── templates/         # HTML templates
├── scripts/           # Utility scripts
└── requirements.txt   # Python dependencies
```

## Development

### Run tests
```bash
python scripts/test_email.py
python scripts/test_gemini.py
```

### Database migrations
```bash
# The app auto-creates tables on startup
# For manual control, use SQLAlchemy migrations
```

## Deployment

### Production Checklist

- [ ] Set strong `SECRET_KEY` in production
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS
- [ ] Set up proper logging
- [ ] Configure CORS if needed
- [ ] Set up monitoring

### Docker Deployment

```bash
docker-compose up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open an issue on GitHub.

## Acknowledgments

- Google Gemini AI for CV analysis
- JobSpy for job scraping
- FastAPI for the excellent framework

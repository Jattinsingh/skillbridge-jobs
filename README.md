# SkillBridge Jobs

A Python-powered job portal prototype where users can paste or upload resume text and get job recommendations based on detected skills, experience, location, salary, and remote preference.

## Features

- Resume text upload or paste
- Python backend for skill and experience detection
- Job matching API with match scores
- Filters for location, salary, and remote jobs
- Responsive frontend with job cards and match reasons

## Project Files

The working website is inside the `outputs` folder.

- `outputs/app.py` - Python backend and API server
- `outputs/index.html` - Website page
- `outputs/script.js` - Frontend logic
- `outputs/styles.css` - Website styling
- `outputs/start_website.bat` - Windows launcher
- `outputs/assets/job-match-dashboard.png` - Website image asset

## Run Locally

On Windows, double-click:

```bat
outputs\start_website.bat
```

Or run manually:

```bat
cd outputs
python app.py
```

Then open:

```text
http://127.0.0.1:8000
```

If `python` is not installed or not on PATH, install Python from https://www.python.org/downloads/ and try again.

## API Endpoints

- `GET /api/jobs` - returns job count and available locations
- `POST /api/match` - analyzes resume text and returns matched jobs

Example request body:

```json
{
  "resume_text": "Frontend Developer with 3 years experience. Skills: HTML CSS JavaScript React.",
  "location": "Bangalore",
  "salary_min": 1200000,
  "remote_only": false
}
```


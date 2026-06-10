from __future__ import annotations

import json
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent

JOBS: list[dict[str, Any]] = [
    {
        "title": "Frontend Developer",
        "company": "BrightHire Labs",
        "location": "Bangalore",
        "remote": True,
        "salaryMin": 900000,
        "salaryMax": 1600000,
        "experience": 2,
        "skills": ["html", "css", "javascript", "react", "typescript", "git"],
    },
    {
        "title": "Full Stack Engineer",
        "company": "CloudNexa",
        "location": "Hyderabad",
        "remote": True,
        "salaryMin": 1400000,
        "salaryMax": 2600000,
        "experience": 3,
        "skills": ["javascript", "react", "node.js", "express", "mongodb", "sql", "aws"],
    },
    {
        "title": "Python Backend Developer",
        "company": "DataForge Systems",
        "location": "Pune",
        "remote": False,
        "salaryMin": 1000000,
        "salaryMax": 1900000,
        "experience": 2,
        "skills": ["python", "django", "flask", "sql", "postgresql", "api", "docker"],
    },
    {
        "title": "Data Analyst",
        "company": "InsightWorks",
        "location": "Mumbai",
        "remote": False,
        "salaryMin": 700000,
        "salaryMax": 1300000,
        "experience": 1,
        "skills": ["excel", "sql", "python", "power bi", "tableau", "statistics"],
    },
    {
        "title": "DevOps Engineer",
        "company": "ScaleGrid",
        "location": "Gurgaon",
        "remote": True,
        "salaryMin": 1500000,
        "salaryMax": 2800000,
        "experience": 4,
        "skills": ["aws", "docker", "kubernetes", "linux", "ci/cd", "terraform", "git"],
    },
    {
        "title": "UI UX Designer",
        "company": "Northstar Studio",
        "location": "Delhi",
        "remote": False,
        "salaryMin": 800000,
        "salaryMax": 1500000,
        "experience": 2,
        "skills": ["figma", "wireframing", "prototyping", "user research", "html", "css"],
    },
    {
        "title": "Machine Learning Engineer",
        "company": "Orbit AI",
        "location": "Bangalore",
        "remote": True,
        "salaryMin": 1800000,
        "salaryMax": 3600000,
        "experience": 3,
        "skills": ["python", "machine learning", "tensorflow", "pytorch", "sql", "statistics", "aws"],
    },
    {
        "title": "QA Automation Engineer",
        "company": "TestPilot",
        "location": "Chennai",
        "remote": True,
        "salaryMin": 800000,
        "salaryMax": 1600000,
        "experience": 2,
        "skills": ["selenium", "javascript", "python", "testing", "api", "git"],
    },
]

SKILL_ALIASES = {
    "node js": "node.js",
    "nodejs": "node.js",
    "react js": "react",
    "postgres": "postgresql",
    "k8s": "kubernetes",
    "cicd": "ci/cd",
    "powerbi": "power bi",
    "ui/ux": "ui ux",
}

SKILL_DICTIONARY = sorted(
    {
        skill
        for job in JOBS
        for skill in job["skills"]
    }
    | {"flask", "django", "figma", "wireframing", "prototyping", "user research", "ui ux"}
)


def normalize(text: str) -> str:
    text = text.lower().replace("+", " plus ")
    text = re.sub(r"[^\w./# -]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_resume(text: str) -> dict[str, Any]:
    normalized = normalize(text)
    detected: set[str] = set()

    for alias, skill in SKILL_ALIASES.items():
        if alias in normalized:
            detected.add(skill)

    for skill in SKILL_DICTIONARY:
        escaped = re.escape(skill)
        if re.search(rf"(^|\s|/|-){escaped}(?=\s|/|-|$)", normalized):
            detected.add(skill)

    years: list[float] = []
    years.extend(
        float(match.group(1))
        for match in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:\+)?\s*(?:years?|yrs?)\s+(?:of\s+)?experience", normalized)
    )
    years.extend(
        float(match.group(1))
        for match in re.finditer(r"experience\s*(?:of|:)?\s*(\d+(?:\.\d+)?)\s*(?:years?|yrs?)", normalized)
    )

    return {
        "skills": sorted(detected),
        "experience": max(years) if years else 0,
    }


def score_job(job: dict[str, Any], profile: dict[str, Any], filters: dict[str, Any]) -> dict[str, Any]:
    skills = set(profile["skills"])
    matched_skills = [skill for skill in job["skills"] if skill in skills]
    skill_ratio = len(matched_skills) / len(job["skills"])
    experience_gap = profile["experience"] - job["experience"]
    experience_score = 0.18 if profile["experience"] == 0 else max(0, min(1, 1 - abs(experience_gap) * 0.16))
    remote_score = 1 if (not filters["remote_only"] or job["remote"]) else 0
    salary_score = 1 if job["salaryMax"] >= filters["salary_min"] else 0
    location_score = 1 if filters["location"] == "any" or job["location"] == filters["location"] else 0.45
    score = round(skill_ratio * 62 + experience_score * 18 + remote_score * 8 + salary_score * 7 + location_score * 5)

    result = dict(job)
    result.update(
        {
            "score": max(0, min(100, score)),
            "matchedSkills": matched_skills,
            "experienceGap": experience_gap,
            "passesFilters": (
                (filters["location"] == "any" or job["location"] == filters["location"])
                and job["salaryMax"] >= filters["salary_min"]
                and (not filters["remote_only"] or job["remote"])
            ),
        }
    )
    return result


def build_match_response(payload: dict[str, Any]) -> dict[str, Any]:
    filters = {
        "location": str(payload.get("location") or "any"),
        "salary_min": int(payload.get("salary_min") or 0),
        "remote_only": bool(payload.get("remote_only")),
    }
    profile = parse_resume(str(payload.get("resume_text") or ""))
    ranked = [
        job
        for job in sorted(
            (score_job(job, profile, filters) for job in JOBS),
            key=lambda item: item["score"],
            reverse=True,
        )
        if job["passesFilters"]
    ]

    return {
        "profile": profile,
        "jobs": ranked,
        "jobCount": len(JOBS),
        "bestScore": ranked[0]["score"] if ranked else 0,
    }


class JobPortalHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, data: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/jobs":
            self.send_json(
                {
                    "jobCount": len(JOBS),
                    "locations": sorted({job["location"] for job in JOBS}),
                }
            )
            return
        super().do_GET()

    def do_POST(self) -> None:
        if self.path != "/api/match":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            self.send_json(build_match_response(payload))
        except (json.JSONDecodeError, ValueError) as exc:
            self.send_json({"error": f"Invalid request: {exc}"}, status=400)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), JobPortalHandler)
    print(f"SkillBridge Jobs is running at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from jobfeed.feed import load, search
import json

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JOBS = load("data/jobs.json")
REQUESTS_FILE = Path("requests.json")


class JobAlertRequest(BaseModel):
    role: str
    city: Optional[str] = ""
    email: str


@app.get("/")
def root():
    return {"message": "Server is running on port 9000"}


@app.get("/jobs")
def get_jobs(city: Optional[str] = None, q: Optional[str] = None):
    return search(JOBS, city=city, role_contains=q, fresher_only=True)

@app.get('/requests', status_code= 200)
def get_job_requests():
    with open("requests.json") as f:
        return json.load(f)


@app.post("/requests", status_code=201)
def create_job_request(body: JobAlertRequest):
    existing = []
    if REQUESTS_FILE.exists():
        content = REQUESTS_FILE.read_text(encoding="utf-8").strip()
        if content:
            existing = json.loads(content)

    entry = {
        "role": body.role.strip(),
        "city": (body.city or "").strip(),
        "email": body.email.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    existing.append(entry)
    REQUESTS_FILE.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    return {"status": "saved", "request": entry}
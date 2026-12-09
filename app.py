import json
import os
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from jobfeed.feed import load, search

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

JOBS = load("data/jobs.json")
REQUESTS_LOCK = threading.Lock()


def get_requests_file() -> Path:
    custom = os.environ.get("REQUESTS_PATH")
    if custom:
        return Path(custom)
    local = Path("requests.json")
    try:
        local.touch(exist_ok=True)
        return local
    except OSError:
        return Path(tempfile.gettempdir()) / "requests.json"


def read_requests_list(path: Path) -> list:
    if not path.exists():
        return []
    try:
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            return []
        data = json.loads(content)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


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


@app.get("/requests", status_code=200)
def get_job_requests():
    try:
        with REQUESTS_LOCK:
            path = get_requests_file()
            items = read_requests_list(path)
        return sorted(items, key=lambda x: x.get("created_at", ""), reverse=True)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not read requests: {exc}")


@app.post("/requests", status_code=201)
def create_job_request(body: JobAlertRequest):
    entry = {
        "role": body.role.strip(),
        "city": (body.city or "").strip(),
        "email": body.email.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        with REQUESTS_LOCK:
            path = get_requests_file()
            existing = read_requests_list(path)
            existing.append(entry)
            path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
        return {"status": "saved", "request": entry}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not save request: {exc}")
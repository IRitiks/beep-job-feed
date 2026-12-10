
from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent

JOBS = load(BASE_DIR / "data" / "jobs.json")

app = FastAPI(
    title="Job Feed API",
    description="Fresher Job Search API",
    version="1.0.0"
)


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None),
    fresher_only: bool = Query(default=True)
):
    return search(
        JOBS,
        city=city,
        role_contains=q,
        fresher_only=fresher_only
    )

from fastapi import FastAPI, Query
from jobfeed.feed import load, search

app = FastAPI()
JOBS = load()

@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None),
    fresher_only: bool = Query(default=True),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
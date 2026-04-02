from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from models import Candidate, CandidateCreate, StatusUpdate, CandidateStatus
from database import db

app = FastAPI(
    title="Candidate Management API",
    description="A recruitment system API to manage candidates through the hiring pipeline.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Candidate Management API is running",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.post("/candidates", response_model=Candidate, status_code=201, tags=["Candidates"])
def create_candidate(candidate: CandidateCreate):
    """
    Create a new candidate.

    - **name**: Full name of the candidate
    - **email**: Valid email address (must be unique)
    - **skill**: Primary skill of the candidate
    - **status**: One of `applied`, `interview`, `selected`, `rejected`
    """
    # Check for duplicate email
    existing = db.get_by_email(candidate.email)
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"A candidate with email '{candidate.email}' already exists.",
        )

    new_candidate = db.create(candidate)
    return new_candidate


@app.get("/candidates", response_model=list[Candidate], tags=["Candidates"])
def get_candidates(
    status: Optional[CandidateStatus] = Query(
        default=None,
        description="Filter candidates by status: applied | interview | selected | rejected",
    )
):
    """
    Retrieve all candidates.

    Optionally filter by **status** using the query parameter:
    - `GET /candidates` — returns all candidates
    - `GET /candidates?status=interview` — returns only candidates in interview stage
    """
    candidates = db.get_all(status=status)
    return candidates


@app.get("/candidates/{candidate_id}", response_model=Candidate, tags=["Candidates"])
def get_candidate(candidate_id: str):
    """
    Retrieve a single candidate by their ID.
    """
    candidate = db.get_by_id(candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with ID '{candidate_id}' not found.",
        )
    return candidate


@app.put("/candidates/{candidate_id}/status", response_model=Candidate, tags=["Candidates"])
def update_candidate_status(candidate_id: str, status_update: StatusUpdate):
    """
    Update the status of a candidate.

    Valid status values: `applied`, `interview`, `selected`, `rejected`
    """
    updated = db.update_status(candidate_id, status_update.status)
    if not updated:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with ID '{candidate_id}' not found.",
        )
    return updated


@app.delete("/candidates/{candidate_id}", status_code=204, tags=["Candidates"])
def delete_candidate(candidate_id: str):
    """
    Delete a candidate by their ID.
    """
    success = db.delete(candidate_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with ID '{candidate_id}' not found.",
        )

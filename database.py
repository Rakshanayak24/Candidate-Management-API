import uuid
from datetime import datetime, timezone
from typing import Optional
from models import Candidate, CandidateCreate, CandidateStatus


class InMemoryDatabase:
    """
    Thread-safe in-memory store for candidates.
    In production, replace this with a real database (PostgreSQL, MongoDB, etc.).
    """

    def __init__(self):
        self._store: dict[str, Candidate] = {}

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)

    def create(self, data: CandidateCreate) -> Candidate:
        candidate_id = str(uuid.uuid4())
        now = self._now()
        candidate = Candidate(
            id=candidate_id,
            name=data.name,
            email=data.email,
            skill=data.skill,
            status=data.status,
            created_at=now,
            updated_at=now,
        )
        self._store[candidate_id] = candidate
        return candidate

    def get_all(self, status: Optional[CandidateStatus] = None) -> list[Candidate]:
        candidates = list(self._store.values())
        if status:
            candidates = [c for c in candidates if c.status == status]
        # Return sorted by creation time, newest first
        return sorted(candidates, key=lambda c: c.created_at, reverse=True)

    def get_by_id(self, candidate_id: str) -> Optional[Candidate]:
        return self._store.get(candidate_id)

    def get_by_email(self, email: str) -> Optional[Candidate]:
        for candidate in self._store.values():
            if candidate.email.lower() == email.lower():
                return candidate
        return None

    def update_status(self, candidate_id: str, status: CandidateStatus) -> Optional[Candidate]:
        candidate = self._store.get(candidate_id)
        if not candidate:
            return None
        updated = candidate.model_copy(
            update={"status": status, "updated_at": self._now()}
        )
        self._store[candidate_id] = updated
        return updated

    def delete(self, candidate_id: str) -> bool:
        if candidate_id not in self._store:
            return False
        del self._store[candidate_id]
        return True


# Singleton instance — shared across the app lifecycle
db = InMemoryDatabase()

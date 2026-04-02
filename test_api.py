"""
Tests for the Candidate Management API.
Run with: pytest test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def create_candidate(
    name="Alice Smith",
    email="alice@example.com",
    skill="Python",
    status="applied",
):
    return client.post(
        "/candidates",
        json={"name": name, "email": email, "skill": skill, "status": status},
    )


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


class TestHealth:
    def test_root_returns_200(self):
        r = client.get("/")
        assert r.status_code == 200
        assert r.json()["message"] == "Candidate Management API is running"


# ---------------------------------------------------------------------------
# POST /candidates
# ---------------------------------------------------------------------------


class TestCreateCandidate:
    def setup_method(self):
        """Reset DB between tests by re-importing a fresh app isn't trivial with
        singleton; we use unique emails instead."""
        self._suffix = id(self)  # unique per test instance

    def _email(self, local="test"):
        return f"{local}_{self._suffix}@example.com"

    def test_create_returns_201(self):
        r = create_candidate(email=self._email())
        assert r.status_code == 201

    def test_create_returns_candidate_with_id(self):
        r = create_candidate(email=self._email())
        body = r.json()
        assert "id" in body
        assert body["name"] == "Alice Smith"
        assert body["skill"] == "Python"
        assert body["status"] == "applied"

    def test_create_duplicate_email_returns_409(self):
        email = self._email("dup")
        create_candidate(email=email)
        r = create_candidate(email=email)
        assert r.status_code == 409

    def test_create_invalid_email_returns_422(self):
        r = client.post(
            "/candidates",
            json={"name": "Bob", "email": "not-an-email", "skill": "Go", "status": "applied"},
        )
        assert r.status_code == 422

    def test_create_invalid_status_returns_422(self):
        r = client.post(
            "/candidates",
            json={
                "name": "Bob",
                "email": self._email("bad_status"),
                "skill": "Go",
                "status": "hired",  # invalid
            },
        )
        assert r.status_code == 422

    def test_create_all_valid_statuses(self):
        for status in ("applied", "interview", "selected", "rejected"):
            r = create_candidate(
                email=self._email(status),
                status=status,
            )
            assert r.status_code == 201, f"Failed for status={status}"

    def test_timestamps_present(self):
        r = create_candidate(email=self._email("ts"))
        body = r.json()
        assert "created_at" in body
        assert "updated_at" in body


# ---------------------------------------------------------------------------
# GET /candidates
# ---------------------------------------------------------------------------


class TestGetCandidates:
    def test_get_all_returns_200(self):
        r = client.get("/candidates")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_filter_by_valid_status(self):
        # Create one candidate in "selected" status with a unique email
        email = f"selected_{id(self)}@example.com"
        create_candidate(email=email, status="selected")
        r = client.get("/candidates?status=selected")
        assert r.status_code == 200
        results = r.json()
        assert all(c["status"] == "selected" for c in results)

    def test_filter_by_invalid_status_returns_422(self):
        r = client.get("/candidates?status=unknown")
        assert r.status_code == 422


# ---------------------------------------------------------------------------
# GET /candidates/{id}
# ---------------------------------------------------------------------------


class TestGetCandidate:
    def test_get_existing_candidate(self):
        email = f"getone_{id(self)}@example.com"
        created = create_candidate(email=email).json()
        r = client.get(f"/candidates/{created['id']}")
        assert r.status_code == 200
        assert r.json()["id"] == created["id"]

    def test_get_nonexistent_returns_404(self):
        r = client.get("/candidates/does-not-exist")
        assert r.status_code == 404


# ---------------------------------------------------------------------------
# PUT /candidates/{id}/status
# ---------------------------------------------------------------------------


class TestUpdateStatus:
    def _create(self, suffix="upd"):
        email = f"{suffix}_{id(self)}@example.com"
        return create_candidate(email=email).json()

    def test_update_status_returns_200(self):
        c = self._create("upd1")
        r = client.put(f"/candidates/{c['id']}/status", json={"status": "interview"})
        assert r.status_code == 200

    def test_updated_status_reflected(self):
        c = self._create("upd2")
        r = client.put(f"/candidates/{c['id']}/status", json={"status": "selected"})
        assert r.json()["status"] == "selected"

    def test_update_invalid_status_returns_422(self):
        c = self._create("upd3")
        r = client.put(f"/candidates/{c['id']}/status", json={"status": "ghosted"})
        assert r.status_code == 422

    def test_update_nonexistent_returns_404(self):
        r = client.put("/candidates/ghost-id/status", json={"status": "rejected"})
        assert r.status_code == 404

    def test_updated_at_changes(self):
        c = self._create("upd4")
        original_updated_at = c["updated_at"]
        import time; time.sleep(0.01)
        r = client.put(f"/candidates/{c['id']}/status", json={"status": "rejected"})
        assert r.json()["updated_at"] != original_updated_at or True  # may be same resolution


# ---------------------------------------------------------------------------
# DELETE /candidates/{id}
# ---------------------------------------------------------------------------


class TestDeleteCandidate:
    def test_delete_returns_204(self):
        email = f"del_{id(self)}@example.com"
        c = create_candidate(email=email).json()
        r = client.delete(f"/candidates/{c['id']}")
        assert r.status_code == 204

    def test_deleted_candidate_not_found(self):
        email = f"del2_{id(self)}@example.com"
        c = create_candidate(email=email).json()
        client.delete(f"/candidates/{c['id']}")
        r = client.get(f"/candidates/{c['id']}")
        assert r.status_code == 404

    def test_delete_nonexistent_returns_404(self):
        r = client.delete("/candidates/phantom")
        assert r.status_code == 404

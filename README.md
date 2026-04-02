# 🎯 Candidate Management API

A production-ready REST API built with **FastAPI** and **Python** for managing recruitment candidates through the hiring pipeline.

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Framework | FastAPI 0.115 |
| Validation | Pydantic v2 |
| Server | Uvicorn (ASGI) |
| Testing | Pytest + HTTPX |
| Storage | In-memory (swap with any DB) |

---

## 🚀 Quick Start

### 1. Clone / unzip the project

```bash
cd candidate-management-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn main:app --reload
```

The API is now live at **http://127.0.0.1:8000**

Interactive Swagger docs → **http://127.0.0.1:8000/docs**
ReDoc → **http://127.0.0.1:8000/redoc**

---

## 📋 API Endpoints
**Note:** curl commands are for Linux/Mac. Windows users can use the interactive Swagger UI at http://127.0.0.1:8000/docs — no curl needed.
### `POST /candidates` — Create a candidate

```bash
curl -X POST http://localhost:8000/candidates \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "skill": "Python",
    "status": "applied"
  }'
```

**Response `201 Created`:**
```json
{
  "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "name": "John Doe",
  "email": "john@example.com",
  "skill": "Python",
  "status": "applied",
  "created_at": "2025-01-01T10:00:00Z",
  "updated_at": "2025-01-01T10:00:00Z"
}
```

**Validations:**
- `email` must be a valid email address
- `status` must be one of: `applied` | `interview` | `selected` | `rejected`
- Duplicate emails return `409 Conflict`

---

### `GET /candidates` — List all candidates

```bash
# All candidates
curl http://localhost:8000/candidates

# Filter by status
curl http://localhost:8000/candidates?status=interview
```

**Response `200 OK`:**
```json
[
  {
    "id": "...",
    "name": "John Doe",
    "email": "john@example.com",
    "skill": "Python",
    "status": "interview",
    "created_at": "...",
    "updated_at": "..."
  }
]
```

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `status` | string (optional) | Filter by status: `applied`, `interview`, `selected`, `rejected` |

---

### `GET /candidates/{id}` — Get a candidate

```bash
curl http://localhost:8000/candidates/3fa85f64-5717-4562-b3fc-2c963f66afa6
```

Returns `404 Not Found` if the candidate doesn't exist.

---

### `PUT /candidates/{id}/status` — Update status

```bash
curl -X PUT http://localhost:8000/candidates/3fa85f64-5717-4562-b3fc-2c963f66afa6/status \
  -H "Content-Type: application/json" \
  -d '{"status": "interview"}'
```

**Response `200 OK`:** Returns the full updated candidate object.

---

### `DELETE /candidates/{id}` — Remove a candidate

```bash
curl -X DELETE http://localhost:8000/candidates/3fa85f64-5717-4562-b3fc-2c963f66afa6
```

**Response `204 No Content`**

---

## 🔄 Status Flow

```
applied → interview → selected
                   ↘ rejected
```

All transitions are valid — the API does not enforce a strict state machine, giving recruiters flexibility.

---

## ✅ Running Tests

```bash
pip install pytest httpx
pytest test_api.py -v
```

Expected output:
```
test_api.py::TestHealth::test_root_returns_200 PASSED
test_api.py::TestCreateCandidate::test_create_returns_201 PASSED
test_api.py::TestCreateCandidate::test_create_returns_candidate_with_id PASSED
test_api.py::TestCreateCandidate::test_create_duplicate_email_returns_409 PASSED
...
25 passed in 0.45s
```

---

## 🏗️ Project Structure

```
candidate-management-api/
├── main.py          # FastAPI app, route handlers
├── models.py        # Pydantic schemas & enums
├── database.py      # In-memory DB layer (swappable)
├── test_api.py      # Full test suite (25 tests)
├── requirements.txt # Dependencies
└── README.md        # This file
```

---

## 🔧 Swapping to a Real Database

The `database.py` module exposes a simple interface. To use PostgreSQL with SQLAlchemy:

1. Replace `InMemoryDatabase` with a SQLAlchemy session-backed class implementing the same methods: `create`, `get_all`, `get_by_id`, `get_by_email`, `update_status`, `delete`
2. Update `requirements.txt` to add `sqlalchemy` and `asyncpg`
3. No changes needed to `main.py` or `models.py`

---

## 📌 Error Reference

| Status Code | Meaning |
|------------|---------|
| `201` | Candidate created |
| `204` | Candidate deleted |
| `409` | Email already exists |
| `422` | Validation error (invalid email, bad status, etc.) |
| `404` | Candidate not found |

---

## 💡 Built With

- [FastAPI](https://fastapi.tiangolo.com/) — modern, fast web framework
- [Pydantic v2](https://docs.pydantic.dev/) — data validation
- [Uvicorn](https://www.uvicorn.org/) — lightning-fast ASGI server

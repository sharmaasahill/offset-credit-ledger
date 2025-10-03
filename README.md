Offset Carbon Credit Ledger (Prototype)
======================================

Small FastAPI service that tracks carbon credits with an append-only event log.

Features
--------
- Deterministic credit ID: same input → same ID
- Append-only lifecycle events: CREATED → RETIRED
- SQLite storage via SQLAlchemy

Quickstart
----------
1) Install dependencies

```bash
python -m pip install -r requirements.txt
```

2) Run the API

```bash
python -m uvicorn app.main:app --reload
```

3) Seed sample data (in another terminal)

```bash
python seed.py
```

4) Try the endpoints

```bash
# Create (idempotent) - body fields: project_name, registry, vintage, quantity, serial_number (optional)
curl -s -X POST http://127.0.0.1:8000/records \
  -H 'content-type: application/json' \
  -d '{"project_name":"Demo","registry":"VCS","vintage":2023,"quantity":10}' | jq

# Retire
curl -s -X POST http://127.0.0.1:8000/records/rec_xxxxxxxxxxxxxxxx/retire | jq

# Get details
curl -s http://127.0.0.1:8000/records/rec_xxxxxxxxxxxxxxxx | jq
```

API
---
- POST `/records`
  - Body: `{ project_name, registry, vintage, quantity, serial_number? }`
  - 201 when created, 200 if it already existed (idempotent)
  - Returns: full record with events

- POST `/records/{id}/retire`
  - Appends a `RETIRED` event. 409 if already retired
  - Returns: full record with events

- GET `/records/{id}`
  - Returns: full record with events

Design Notes & Reflection
-------------------------
1) How did you design the ID so it’s always the same for the same input?

The ID is a SHA-256 hash (first 32 hex chars) of a canonical JSON object built from the four required fields: `project_name` and `registry` lowercased/trimmed, plus `vintage` and `quantity` as integers. We exclude optional fields (e.g., `serial_number`) by design so that the same logical lot produces the same ID. Code: `app/id_utils.py`.

2) Why use an event log instead of updating the record directly?

An append-only event log preserves the full lifecycle (created → retired) and prevents accidental data loss or double selling. Auditors can reconstruct the state at any time from immutable events, which improves transparency.

3) If two people tried to retire the same credit at the same time, what would break? How would you fix it?

Two concurrent `RETIRED` events could be inserted, leading to double retirement. To prevent this, the `events` table includes a uniqueness guard: a nullable `retire_unique` column that is set to the `record_id` only for `RETIRED` events and left NULL otherwise, with a unique constraint on it. Because SQLite allows many NULLs but only one non-NULL per unique column, at most one `RETIRED` event per record is allowed. The code catches the uniqueness violation and returns HTTP 409.

4) Why not just mark a `retired` boolean on the record?

The event-sourced approach avoids in-place mutation, keeps a tamper-evident history, and aligns with Offset’s principle that “nothing is ever deleted.”

Notes
-----
- This is a simple prototype. A production system would add migrations, request validation nuances, stronger ID collision checks, authentication, and registry integrations.






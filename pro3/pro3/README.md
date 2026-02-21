# Adaptive E-Learning Platform with Knowledge Tracing

An LMS prototype that adapts content difficulty based on learner behavior using a mastery model (Bayesian Knowledge Tracing).

## Features
- Adaptive recommendations driven by per-skill mastery
- Telemetry events and attempts log
- Instructor policy controls (mastery threshold)
- Analytics endpoints (overview, skill, item)
- Minimal learner and instructor web UI

## Quick Start

### Backend
```bash
cd pro3
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m backend.app.init_db
uvicorn app.main:app --reload --app-dir backend
```

### Frontend
Open the learner app at:
```
http://localhost:8000/app/index.html
```

Instructor dashboard:
```
http://localhost:8000/app/instructor.html
```

## API Highlights
- `POST /api/learners` create learner
- `POST /api/attempts` submit response and update mastery
- `GET /api/learners/{id}/recommendations` adaptive next item
- `POST /api/policies` instructor mastery threshold
- `GET /api/analytics/overview` summary analytics

## Notes
- Sample data is seeded via `backend/app/init_db.py`.
- Database stored at `backend/app/data.db` by default.

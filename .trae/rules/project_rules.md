# DataMind Project Rules for Trae

## Project Overview

DataMind is an Intelligent Data Analysis Platform with:
- **Backend**: FastAPI (Python)
- **Frontend**: Vanilla HTML/CSS/JS with ECharts
- **Database**: SQLite (dev) / PostgreSQL (prod)

## Common Tasks

### Start Development Server

**Backend (Port 8000):**
```bash
cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend (Port 3000):**
```bash
cd docs/frontend && python -m http.server 3000
```

### Run Tests
```bash
cd backend && pytest
```

### Build Docker Images
```bash
cd backend && docker-compose build
```

## Code Style

- Python: Follow PEP 8, use type hints
- JavaScript: ES6+, no framework dependencies
- CSS: Use CSS variables for theming

## Important Paths

- Backend API: `backend/app/main.py`
- Frontend Entry: `docs/frontend/index.html`
- API Client: `docs/frontend/api.js`
- App Logic: `docs/frontend/app.js`
- Database: `backend/datamind.db`

## Environment Variables

Required for production:
- `SECRET_KEY`
- `DATABASE_URL`
- `DOCKERHUB_USERNAME`

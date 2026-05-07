---
name: "datamind-deployer"
description: "Deploys DataMind analytics platform to local or cloud environments. Invoke when user asks to deploy, run, or start the DataMind project."
---

# DataMind Deployer

This skill deploys and manages the DataMind Intelligent Data Analysis Platform.

## Project Structure

```
DAToolkit/
├── backend/              # FastAPI backend
│   ├── app/             # Application code
│   ├── requirements.txt # Python dependencies
│   └── Dockerfile       # Container configuration
├── docs/frontend/       # Frontend (HTML/CSS/JS)
└── .trae/skills/       # Trae skills
```

## Deployment Commands

### Local Development

**Start Backend:**
```bash
cd backend
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Start Frontend:**
```bash
cd docs/frontend
python -m http.server 3000
```

### Docker Deployment

**Build and Run:**
```bash
cd backend
docker-compose up -d
```

**Stop:**
```bash
docker-compose down
```

## Environment Variables

Required in `.env`:
- `SECRET_KEY` - Production secret key
- `DATABASE_URL` - Database connection string
- `DOCKERHUB_USERNAME` - Docker Hub username (for cloud deployment)

## Cloud Deployment

### GitHub Actions (Automatic)

1. Set GitHub Secrets:
   - `DOCKERHUB_USERNAME`
   - `DOCKERHUB_TOKEN`
   - `SERVER_HOST`
   - `SERVER_USERNAME`
   - `SERVER_PASSWORD`

2. Push to `main` branch triggers auto-deploy

### Manual Cloud Deploy

```bash
# On server
mkdir -p /opt/datamind
cd /opt/datamind
docker-compose -f docker-compose.prod.yml up -d
```

## Ports

| Service | Port | URL |
|---------|------|-----|
| Backend API | 8000 | http://localhost:8000 |
| API Docs | 8000 | http://localhost:8000/docs |
| Frontend | 3000 | http://localhost:3000 |

## Test Credentials

- Username: `demo`
- Password: `demo123`

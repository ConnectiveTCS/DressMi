# DressMi — Smart Wardrobe AI Outfit Preview

> "Dress to Impress" — Digitally organise your wardrobe and preview outfits on full-body images using AI virtual try-on technology.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, Django 5.x, Django REST Framework, drf-spectacular |
| Frontend | Flutter (Dart), Riverpod, go_router |
| Database | PostgreSQL 16 |
| Cache/Queue | Redis 7 + Celery + Celery Beat |
| Object Storage | MinIO (S3-compatible) |
| AI Try-On | Fashn.ai API |
| Auth | JWT via djangorestframework-simplejwt |
| Infrastructure | Docker Compose, Nginx, Gunicorn |

## Project Structure

```
DressMi/
├── .github/
│   ├── agents/          # 11 role-based AI agent files
│   ├── prompts/         # 8 reusable task prompt templates
│   └── copilot-instructions.md
├── backend/
│   ├── config/          # Django settings (base/dev/prod), celery, urls
│   └── apps/
│       ├── core/        # TimeStampedModel base
│       ├── users/       # User, UserProfile, auth, quota
│       ├── body_images/ # BodyImage upload + validation
│       ├── wardrobe/    # ClothingItem CRUD
│       ├── outfits/     # OutfitSelection (OCR1–OCR6)
│       ├── tryon/       # GeneratedPreview + Fashn.ai
│       └── generation/  # GenerationJob, GenerationUsage, Celery tasks
├── frontend/
│   └── lib/
│       ├── core/        # API client, providers, router, theme, shell
│       └── features/    # auth, wardrobe, body_images, outfit_builder, tryon, saved_outfits
└── infrastructure/
    ├── docker-compose.yml
    └── nginx/nginx.conf
```

## Quick Start

### 1. Backend (Docker)

```bash
cd infrastructure
cp ../backend/.env.example ../backend/.env
# Edit .env with your secrets
docker compose up --build
```

If Docker Desktop cannot reach Docker Hub in your environment, set `PYTHON_BASE_IMAGE` to a locally available mirror or preloaded image before running Compose.

Services started:

- **api** — Django/Gunicorn on port 8000 (behind Nginx on port 80)
- **db** — PostgreSQL 16
- **redis** — Redis 7
- **minio** — Object storage (API port 9000, console port 9001)
- **celery-worker** — Background task worker
- **celery-beat** — Scheduled task runner
- **nginx** — Reverse proxy on port 80

### 2. Run Migrations

```bash
docker compose exec api python manage.py migrate
docker compose exec api python manage.py createsuperuser
```

### 3. Frontend (Flutter)

```bash
cd frontend
flutter pub get
flutter run
```

## Key Business Rules

- **30 free AI try-on generations per month** per user (BR11)
- Outfit must be: **one dress** OR **one top + one bottom** (OCR1–OCR4)
- Consent required before first body image upload (NFR12)
- All generated previews labelled as AI Preview (BR7)
- Users own all their data and can delete it (BR8)

## API Documentation

OpenAPI schema available at `/api/schema/` (Swagger UI at `/api/docs/`) when running.

## Environment Variables

Copy `backend/.env.example` to `backend/.env` and fill in:

- `SECRET_KEY` — Django secret key
- `DATABASE_URL` — PostgreSQL connection URL
- `REDIS_URL` — Redis connection URL
- `MINIO_ACCESS_KEY` / `MINIO_SECRET_KEY` — MinIO credentials
- `FASHN_API_KEY` — Fashn.ai API key

## Running Tests

```bash
cd backend
pytest
```
# DressMi — Workspace AI Instructions

## Project Overview
DressMi ("Dress to Impress") is a smart wardrobe AI outfit preview app. Users digitally organise their wardrobe and preview outfits on full-body images using AI virtual try-on technology.

## Tech Stack
- **Backend**: Python 3.12, Django 5.x, Django REST Framework, drf-spectacular (OpenAPI)
- **Frontend**: Flutter (Dart), Riverpod state management, go_router navigation
- **Database**: PostgreSQL 16
- **Cache / Queue broker**: Redis 7
- **Background jobs**: Celery + Celery Beat
- **Object storage**: MinIO (S3-compatible, local/self-hosted)
- **AI try-on**: Fashn.ai API
- **Image validation**: Pillow + OpenCV (Python)
- **Infrastructure**: Docker Compose, Nginx, Gunicorn
- **Auth**: JWT via djangorestframework-simplejwt

## Project Structure
```
c:\DressMi\
├── .github/
│   ├── agents/          # Role-based .agent.md files
│   ├── prompts/         # Reusable .prompt.md task templates
│   └── copilot-instructions.md
├── backend/
│   ├── config/          # Django project settings, urls, wsgi, asgi
│   └── apps/
│       ├── users/       # UserProfile, auth, generation quota
│       ├── body_images/ # BodyImage model, upload, validation
│       ├── wardrobe/    # ClothingItem model, CRUD, filtering
│       ├── outfits/     # OutfitSelection, combination rules
│       ├── tryon/       # GeneratedPreview, Fashn.ai integration
│       └── generation/  # GenerationJob, GenerationUsage, cost tracking
├── frontend/
│   └── lib/
│       ├── core/        # API client, shared widgets, theme
│       └── features/    # auth, wardrobe, body_images, outfit_builder, tryon, saved_outfits
└── infrastructure/      # docker-compose.yml, nginx, minio config
```

## MVP Scope Boundaries

### Supported Clothing Types (MVP)
- **tops** — shirts, T-shirts, blouses, jerseys
- **bottoms** — pants, jeans, skirts, shorts
- **dresses** — treated as complete outfit items

### NOT in MVP
- Shoes, jackets, accessories
- Layered outfits
- Subscription billing or paid credits
- Barcode/QR scanning
- Online store imports
- Social sharing or e-commerce
- Automatic outfit recommendations
- Live body scanning
- Brand/size/material tracking

## Outfit Combination Rules (OCR1–OCR6)
- **OCR1**: A top can be combined with a bottom.
- **OCR2**: A dress is a complete outfit item.
- **OCR3**: A dress CANNOT be combined with a top or bottom.
- **OCR4**: Must select either one dress OR one top + one bottom before generating.
- **OCR5**: Shoes, jackets, accessories are not selectable in the MVP outfit builder.
- **OCR6**: The AI try-on must use either the default body image or a user-selected body image.

## Clothing Metadata Rules (MR1–MR7)
- **MR1**: Every clothing item MUST have a category (top/bottom/dress).
- **MR2**: Every clothing item SHOULD have a colour.
- **MR3**: Every clothing item SHOULD have at least one occasion.
- **MR4**: Every clothing item SHOULD have at least one season.
- **MR5**: Occasion and season allow multiple selections.
- **MR6**: Brand, size, price, material, notes are NOT required in MVP.
- **MR7**: Use predefined options (enums/choices), NOT free text, for all metadata fields.

### Predefined Metadata Values
- **Colours**: black, white, blue, red, beige, green, grey, pink, yellow, orange, purple, brown, navy, multicolour
- **Occasions**: casual, work, formal, party, gym, travel
- **Seasons**: summer, winter, spring, autumn, all-season

## Business Rules (BR1–BR14)
- **BR1**: User must have at least one body image before generating a try-on.
- **BR4**: User must have at least one clothing item before creating an outfit.
- **BR5**: Clothing must be categorised as top, bottom, or dress.
- **BR7**: Generated previews must be labelled "AI Preview — not a guaranteed real-world representation."
- **BR8**: Users must be able to delete all their body images and wardrobe data.
- **BR9**: Reject/flag images that are blurry, badly lit, incomplete, or unsuitable.
- **BR11**: Each user gets **30 free AI try-on generations per month**.
- **BR12**: Prevent generation once the monthly limit is reached.
- **BR13**: Failed generations SHOULD NOT count against the user's allowance where technically possible.

## AI Generation Limits
- Monthly free limit: **30 generations per user**
- Reset period: monthly (Celery Beat scheduled task)
- Users must see remaining generations at all times (NFR8)
- Track per-user: `GenerationUsage.generations_used`, `GenerationUsage.reset_date`
- `GenerationJob.counted_against_limit` — only set True after successful generation

## Non-Functional Requirements
- **NFR1**: Tablet-first UI (primary breakpoint ≥600dp wide)
- **NFR2**: Protect all user body images, clothing images, and generated previews — user-scoped access only
- **NFR5**: Interface must be simple for non-technical users
- **NFR7**: Metadata selection uses chips/quick-select, NOT long forms
- **NFR8**: Generation limit always visible in the UI
- **NFR12**: Show consent + privacy message before storing first body image

## Coding Conventions

### Backend (Django)
- Apps live in `backend/apps/`; each has `models.py`, `serializers.py`, `views.py`, `urls.py`, `tests.py`
- All models extend a `TimeStampedModel` base with `created_at`, `updated_at`
- Image files are stored in MinIO via `django-storages`; only the object key/URL is stored in PostgreSQL
- Use `select_related` and `prefetch_related` to avoid N+1 queries
- All endpoints require authentication except `/auth/register/` and `/auth/login/`
- Enforce user ownership at the queryset level (`queryset.filter(user=request.user)`)
- Generation limit check must happen atomically using `select_for_update()` before queuing

### Frontend (Flutter)
- Feature-based folder structure: each feature has `providers/`, `screens/`, `widgets/`, `models/`
- State management: Riverpod with `AsyncNotifierProvider` for async data
- Navigation: go_router with named routes
- Tablet layout: `NavigationRail` (sidebar) for screens ≥600px, `NavigationBar` (bottom) for mobile
- Responsive breakpoint: `MediaQuery.of(context).size.width >= 600`
- Metadata selection uses `FilterChip` widgets — never text input fields
- All API calls go through `lib/core/api/api_client.dart` (Dio with interceptors)
- JWT tokens stored in `flutter_secure_storage`

## Environment Variables
All secrets live in `backend/.env` (never committed):
```
SECRET_KEY=
DEBUG=False
DATABASE_URL=postgres://dressMi:dressMi@db:5432/dressMi
REDIS_URL=redis://redis:6379/0
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=
MINIO_SECRET_KEY=
MINIO_BUCKET_NAME=dressMi
FASHN_API_KEY=
FASHN_API_BASE_URL=https://api.fashn.ai/v1
```

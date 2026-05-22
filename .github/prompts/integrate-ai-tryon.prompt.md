---
name: "Integrate AI Try-On"
description: "Wire a Fashn.ai API call into a DressMi Celery task with status tracking, generation limit enforcement, and error handling."
agent: agent
argument-hint: "What aspect to implement, e.g. 'top+bottom outfit generation' or 'dress generation'"
---

Implement the Fashn.ai AI try-on integration for DressMi.

**Task**: $input

## Implementation Requirements

### 1. Celery Task (generation/tasks.py)
```python
@shared_task(bind=True, max_retries=3)
def generate_tryon_task(self, job_id: int):
```
The task must:
- Update `GenerationJob.status` to `processing` at start
- Get presigned MinIO URLs for body image and clothing image(s)
- Map DressMi categories to Fashn.ai categories:
  - `top` → `tops`, `bottom` → `bottoms`, `dress` → `one-pieces`
- POST to `{FASHN_API_BASE_URL}/run` with Authorization header
- Poll `GET {FASHN_API_BASE_URL}/status/{prediction_id}` with exponential backoff (2s, 4s, 8s, max 5 retries)
- On success: download result image, upload to MinIO, create `GeneratedPreview`
- **Only** increment `GenerationUsage.generations_used` on confirmed success (BR13)
- Use `select_for_update()` when updating usage count
- On failure: set `GenerationJob.status = 'failed'`, store `failure_reason`, do NOT increment usage
- Store `cost_estimate` on the job record

### 2. View (tryon/views.py)
The `POST /tryon/generate/` endpoint must:
- Check `GenerationUsage` with `select_for_update()` before queuing (BR12)
- Validate that user has a body image (BR1)
- Validate the outfit selection is valid (OCR4)
- Return `{"job_id": <id>, "status": "pending"}` immediately — never block

### 3. Status Polling (tryon/views.py)
`GET /tryon/status/{job_id}/` returns:
```json
{"job_id": 1, "status": "processing|complete|failed", "preview_url": null|"url", "failure_reason": null|"reason"}
```

## Output Files
- `generation/tasks.py` — Celery task implementation
- `tryon/views.py` — generate + status endpoints
- `tryon/serializers.py` — request/response serializers

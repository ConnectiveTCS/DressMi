---
name: "Build API Endpoint"
description: "Generate a complete DRF ViewSet, serializer, URL routing, and test stub for a named DressMi API endpoint."
agent: agent
argument-hint: "Endpoint name and purpose, e.g. 'clothing item CRUD with filtering'"
---

Generate a complete Django REST Framework endpoint for DressMi.

**Endpoint requested**: $input

## Requirements
Follow the DressMi backend conventions:

1. **Model** (if new): extend `TimeStampedModel`, include all required fields
2. **Serializer**: validate business rules relevant to this endpoint
   - For clothing: enforce MR1 (category required), MR7 (predefined choices only)
   - For outfits: enforce OCR1–OCR4 combination rules
   - For generation: enforce BR11/BR12 limit check using `select_for_update()`
3. **ViewSet**: use `ModelViewSet` or `GenericAPIView` as appropriate
   - All views require `IsAuthenticated`
   - Queryset MUST filter by `user=self.request.user`
4. **URL routing**: add to the appropriate app `urls.py` using `DefaultRouter`
5. **Tests**: cover happy path + at least 2 failure cases

## Output Structure
Produce code for these files (only what's needed for this endpoint):
- `backend/apps/<app>/models.py` additions
- `backend/apps/<app>/serializers.py`
- `backend/apps/<app>/views.py`
- `backend/apps/<app>/urls.py`
- `backend/apps/<app>/tests.py` (test class with 3+ test methods)

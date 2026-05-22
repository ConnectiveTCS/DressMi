---
name: "Write Tests"
description: "Write Django or Flutter tests for a DressMi feature, ensuring outfit rules, generation limits, metadata validation, and access control are covered."
agent: agent
argument-hint: "Feature to test, e.g. 'outfit combination rules' or 'generation limit enforcement'"
---

Write comprehensive tests for DressMi.

**Feature to test**: $input

## Django Test Requirements
Use `pytest-django` + `APIClient`. Structure:
```python
import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client
```

### Required Coverage by Domain

**Outfit Rules (OCR1–OCR4)** — must include:
- Valid top+bottom combo accepted
- Valid dress alone accepted
- Dress+top rejected (HTTP 400)
- Dress+bottom rejected (HTTP 400)
- Top alone rejected (HTTP 400)
- Bottom alone rejected (HTTP 400)

**Generation Limits (BR11–BR13)** — must include:
- User starts with 30 allowance
- 30th generation succeeds
- 31st generation returns HTTP 429
- Failed Celery task does NOT decrement allowance
- Concurrent requests don't over-decrement (use threading test)

**Metadata Validation (MR1, MR7)** — must include:
- Missing category rejected
- Invalid category value rejected
- Free-text colour rejected (only predefined values)
- Multiple occasions accepted
- Multiple seasons accepted

**Ownership (NFR2)** — must include:
- User A cannot GET user B's clothing items
- User A cannot DELETE user B's body image
- Unauthenticated requests return 401

## Flutter Test Requirements
Use `flutter_test` + `mocktail`. Structure:
```dart
void main() {
  group('FeatureName', () {
    testWidgets('description', (tester) async {
      // Arrange: set up mock providers
      // Act: pump widget, interact
      // Assert: find widgets, check state
    });
  });
}
```

Must cover:
- Generate button is disabled when outfit is invalid (OCR4)
- Dress selection clears top/bottom (OCR3 UI)
- Generation counter displays correct value
- FilterChip selection updates state correctly

## Output
Complete test file(s) ready to run with `pytest` or `flutter test`

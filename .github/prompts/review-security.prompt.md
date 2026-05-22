---
name: "Review Security"
description: "Audit a DressMi file or endpoint for OWASP Top 10 issues, image access control, JWT handling, and privacy compliance."
agent: agent
argument-hint: "File path or feature to review, e.g. 'tryon/views.py' or 'body image upload endpoint'"
---

Perform a security and privacy audit for DressMi.

**Target**: $input

## Security Review Checklist

### Access Control (OWASP A01)
- [ ] Every queryset uses `filter(user=request.user)` or equivalent
- [ ] Object-level permissions checked before any write/delete
- [ ] No ID enumeration possible (e.g. user A can't access user B's resource via ID)
- [ ] Presigned MinIO URLs are time-limited (≤1 hour)

### Cryptographic Failures (OWASP A02)
- [ ] Sensitive data not logged
- [ ] JWT tokens not returned in URL params
- [ ] `.env` referenced, not hardcoded values
- [ ] `DEBUG=False` in production settings path

### Injection (OWASP A03)
- [ ] No raw SQL (use Django ORM only)
- [ ] File upload: MIME type validated server-side (not just extension)
- [ ] No user-controlled file paths stored

### Authentication (OWASP A07)
- [ ] All views have `permission_classes = [IsAuthenticated]` except register/login
- [ ] JWT token expiry is configured (access: 15min, refresh: 7 days)
- [ ] No sensitive operations possible with expired token

### Privacy (NFR2, NFR12, GDPR-aware)
- [ ] Body image consent captured before first upload (`UserProfile.body_image_consent_at`)
- [ ] Delete operations cascade to MinIO file deletion (not just DB record)
- [ ] User account deletion removes all associated files from MinIO
- [ ] Generated previews accessible only to owning user

### Image Upload Security
- [ ] Max file size enforced (10MB body images, 5MB clothing)
- [ ] MIME type whitelist: `image/jpeg`, `image/png`, `image/webp`
- [ ] Image saved with a UUID-based key (never the original filename)

## Output Format
For each issue found:
- **Severity**: Critical / High / Medium / Low
- **Location**: file + line
- **Issue**: description
- **Fix**: concrete code change

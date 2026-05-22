---
name: "Review Requirements"
description: "Check a proposed feature, change, or implementation against the DressMi MVP requirements document for scope compliance and rule adherence."
agent: agent
argument-hint: "Feature or change to review, e.g. 'adding a jacket category' or 'allowing free-text colour input'"
---

Review the following against the DressMi MVP requirements.

**Proposed change**: $input

## Review Framework

### 1. Scope Check
Is this in the MVP scope?

**In scope**: user profile, full-body images, clothing (top/bottom/dress only), metadata (colour/occasion/season via predefined chips), outfit builder (OCR1–OCR4), AI try-on (30/month limit), generation counter, save/delete previews.

**Out of scope**: shoes, jackets, accessories, subscriptions, paid credits, QR scanning, online store imports, social sharing, e-commerce, automatic recommendations, live scanning, brand/size/material tracking.

→ **Decision**: In scope / Out of scope / Partial (explain what part is in scope)

### 2. Rule Compliance Check
Does this change comply with all applicable rules?

Check against:
- **OCR1–OCR6** (outfit combination rules) if it touches outfit builder or clothing categories
- **MR1–MR7** (metadata rules) if it touches clothing metadata
- **BR1–BR14** (business rules) if it touches images, outfits, or AI generation
- **NFR1–NFR13** (non-functional) if it touches UI layout, security, or performance

→ **Conflicts**: list any rules this change would violate

### 3. Risk Assessment
Does this introduce any of the key risks from section 14.5?
- AI cost increase
- Reduced trust in AI results
- Privacy/GDPR exposure
- Scope creep toward later phases

### 4. Verdict
- ✅ **Approved**: proceed as described
- ⚠️ **Approved with conditions**: proceed only if [conditions]
- ❌ **Rejected**: out of scope / violates rules [rule IDs]

Provide a clear, brief rationale for the verdict.

---
name: "Generate Migration"
description: "Create or review a Django database migration for a DressMi model change."
agent: agent
argument-hint: "Model change description, e.g. 'add thumbnail_url field to ClothingItem'"
---

Generate or review a Django migration for DressMi.

**Migration task**: $input

## Steps
1. Show the relevant model change in `models.py`
2. Provide the migration file content (or explain what `makemigrations` will generate)
3. Check for:
   - Correct `app_label` and migration name
   - `dependencies` list referencing the previous migration
   - `ReversibleOperation` — is the migration reversible? If not, note it
   - Data migrations: if transforming existing data, use `RunPython` with a reverse function
   - Index additions for new query patterns (e.g. filtering by `user`, `category`, `status`)

## DressMi Migration Conventions
- Migrations live in `backend/apps/<app>/migrations/`
- Always include `__init__.py` in migrations folder
- For new ForeignKey fields, specify `on_delete` explicitly:
  - User deletion cascades: `on_delete=models.CASCADE`
  - Soft references: `on_delete=models.SET_NULL, null=True`
- Add `db_index=True` for fields used in `.filter()` calls:
  - `ClothingItem.category`, `ClothingItem.user`
  - `BodyImage.user`, `BodyImage.is_default`
  - `GenerationJob.status`, `GenerationJob.user`

## Output
1. Updated `models.py` snippet showing the change
2. Full migration file content
3. Any `RunPython` data migration if needed

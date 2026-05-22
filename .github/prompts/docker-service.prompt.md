---
name: "Docker Service"
description: "Add or configure a Docker Compose service for the DressMi infrastructure stack."
agent: agent
argument-hint: "Service to add or configure, e.g. 'celery-beat' or 'nginx with static file serving'"
---

Add or configure a Docker Compose service for DressMi.

**Service**: $input

## DressMi Docker Compose Conventions

### Existing Services
| Service | Image | Key Config |
|---------|-------|-----------|
| `db` | `postgres:16-alpine` | health check with `pg_isready` |
| `redis` | `redis:7-alpine` | health check with `redis-cli ping` |
| `minio` | `minio/minio:latest` | ports 9000/9001, private bucket |
| `api` | Custom Dockerfile | depends on db, redis, minio |
| `celery-worker` | Same as api | `celery -A config worker` |
| `celery-beat` | Same as api | `celery -A config beat` |
| `nginx` | `nginx:alpine` | proxy to api:8000 |

### Service Template
```yaml
service-name:
  image: image:tag
  restart: unless-stopped
  env_file: .env
  depends_on:
    dependency:
      condition: service_healthy
  healthcheck:
    test: [...]
    interval: 10s
    timeout: 5s
    retries: 5
  networks:
    - dressMi-network
```

### Requirements for the New Service
- Always use `restart: unless-stopped`
- Always reference `env_file: .env` (never hardcode secrets)
- Add health check if service is a dependency for another
- Use named network `dressMi-network` (bridge driver)
- If it uses the Django codebase, base on the same Dockerfile as `api`
- Add to `depends_on` of any service that needs it

## Output
1. The new service block to add to `infrastructure/docker-compose.yml`
2. Any new Nginx config snippets if relevant
3. Any new environment variables needed in `.env.example`

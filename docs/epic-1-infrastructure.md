# docs/epic-1-infrastructure.md

## Эпик 1 — Инфраструктура

**Ветка:** `feature/epic-1-infrastructure` (от `develop`)

**Ссылка на PR:** —

### Задачи

- [ ] 1. `docker-compose.dev.yml`: `db` (postgres:16-alpine, healthcheck pg_isready, порт 5432), `api` (python:3.14-slim, порт 8000, зависит от db), `web` (node:20-alpine Next.js standalone, порт 3000, зависит от api).
- [ ] 2. `backend/Dockerfile` на `python:3.14-slim`, зависимости: `fastapi`, `uvicorn[standard]`, `sqlalchemy>=2.0.36`, `psycopg[binary]>=3.2`, `pydantic>=2.10`, `pytest>=8.3`.
- [ ] 3. `frontend/Dockerfile`: Next.js standalone сборка (как сейчас — не ломать working build).
- [ ] 4. `backend/apply_seed.py` — применяет `backend/scripts/seed.sql` в БД (idempotent, ON CONFLICT; запускается вручную после `make up`).
- [ ] 5. `.env.example` — переменные для market_pulse.
- [ ] 6. `make up` поднимает всё, `/health` отвечает, фронт открывается.

### Ограничение

- Не менять существующий Makefile и `entrypoint.sh`/`run_migrations.py`.

### Критерии готовности

- [ ] `make up` поднимает db+api+web
- [ ] `/health` отвечает
- [ ] Фронт открывается

### Ссылка на PR/ветку

—

# PLAN.md — EXPIM market_pulse

Копия плана реализации с отметками `[x]` напротив выполненных эпиков.
Отмечать только после проверки и подтверждения пользователем.

## Эпики

- [x] **Epic 0 — Подготовка** (ветка `feature/epic-0-podgotovka`)
- [x] **Epic 1 — Инфраструктура** (ветка `feature/epic-1-infrastructure`)
- [x] **Epic 2 — БД** (ветка `feature/epic-2-db`)
- [x] **Epic 3 — Бекенд: структура проекта** (ветка `feature/epic-3-backend-structure`)
- [x] **Epic 4 — FIFO и бизнес-логика** (ветка `feature/epic-4-backend-fifo-tests`)
- [ ] **Epic 5 — API** (ветка `feature/epic-5-api`)
- [ ] **Epic 6 — Фронтенд** (ветка `feature/epic-6-frontend`)
- [ ] **Epic 7 — Документация** (ветка `feature/epic-7-docs`)
- [ ] **Epic 8 — Проверка и упаковка** (ветка `feature/epic-8-verification`)

## Стратегия веток

1. Ветка `develop` создана от `main` — долгоживущая, над ней работают все эпики.
2. Каждый эпик — отдельная фича-ветка от `develop`: `feature/epic-0-podgotовка`, `feature/epic-1-infrastructure`, ..., `feature/epic-8-verifikatsiya`.
3. PR в `develop` — только после завершения всех задач эпика и проверки.
4. После всех эпиков — PR `develop → main` (релиз).

## Зависимости

0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 (линейно).

## Документация по эпикам

Каждый файл `docs/epic-*.md` содержит: список задач эпика, чекбоксы выполнения, критерии готовности, ссылку на PR/ветку.

- `docs/epic-0-podgotovka.md`
- `docs/epic-1-infrastructure.md`
- `docs/epic-2-db.md`
- `docs/epic-3-backend-structure.md`
- `docs/epic-4-fifo.md`
- `docs/epic-5-api.md`
- `docs/epic-6-frontend.md`
- `docs/epic-7-docs.md`
- `docs/epic-8-verification.md`

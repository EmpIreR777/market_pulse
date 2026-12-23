.PHONY: up down logs clean seed seed-3months

up:
	docker compose -f docker-compose.dev.yml up -d --build

down:
	docker compose -f docker-compose.dev.yml down

logs:
	docker compose -f docker-compose.dev.yml logs -f

clean:
	docker compose -f docker-compose.dev.yml down -v

seed:
	docker compose -f docker-compose.dev.yml exec backend python /backend/scripts/apply_seed.py

seed-3months:
	docker compose -f docker-compose.dev.yml exec backend bash -c "PYTHONPATH=/backend python /backend/scripts/apply_seed_3months.py seed_3months.sql"

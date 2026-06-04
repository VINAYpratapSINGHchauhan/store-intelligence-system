.PHONY: up down test lint seed

up:
	docker compose up --build

down:
	docker compose down -v

test:
	pytest tests/ -v --cov=app --cov=pipeline --cov-report=term-missing

lint:
	ruff check app/ pipeline/ tests/

seed:
	python scripts/seed_events.py  # synthetic event generator

logs:
	docker compose logs -f api
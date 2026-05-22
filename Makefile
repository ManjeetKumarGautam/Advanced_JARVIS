.PHONY: install dev run test lint format clean docker-up docker-down db-init db-migrate

# --- Installation ---
install:
	pip install -r requirements.txt

dev:
	pip install -r requirements-dev.txt

# --- Running ---
run:
	python -m jarvis.main

run-backend:
	uvicorn jarvis.app:create_app --factory --host 127.0.0.1 --port 8741 --reload

run-ui:
	python -m ui.app

# --- Testing ---
test:
	pytest tests/ -v --cov=jarvis --cov-report=html

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

# --- Code Quality ---
lint:
	ruff check jarvis/ ui/ config/ tests/

format:
	ruff format jarvis/ ui/ config/ tests/

typecheck:
	mypy jarvis/ --ignore-missing-imports

# --- Database ---
db-init:
	python scripts/setup_db.py

db-migrate:
	alembic upgrade head

db-revision:
	alembic revision --autogenerate -m "$(msg)"

# --- Docker ---
docker-up:
	docker-compose up --build -d

docker-down:
	docker-compose down

# --- Cleanup ---
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf htmlcov .coverage .pytest_cache .mypy_cache .ruff_cache dist build *.egg-info

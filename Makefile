.PHONY: help install-backend install-frontend install dev-backend dev-frontend dev test lint clean

help:
	@echo "Available commands:"
	@echo "  install-backend   - Install backend dependencies"
	@echo "  install-frontend  - Install frontend dependencies"
	@echo "  install           - Install all dependencies"
	@echo "  dev-backend       - Run backend development server"
	@echo "  dev-frontend      - Run frontend development server"
	@echo "  dev               - Run both servers (requires tmux)"
	@echo "  test              - Run backend tests"
	@echo "  lint              - Run linting"
	@echo "  clean             - Clean build artifacts"

install-backend:
	cd backend && pip install -e ".[dev]"

install-frontend:
	cd frontend && npm install

install: install-backend install-frontend

dev-backend:
	cd backend && uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest -v --cov=src

lint:
	cd backend && ruff check src tests
	cd frontend && npm run lint

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".next" -exec rm -rf {} + 2>/dev/null || true

.DEFAULT_GOAL := help
BACKEND := backend
UV := cd $(BACKEND) && PYTHONPATH=. uv run

help: ## Показать список команд
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "} {printf "  make %-10s %s\n", $$1, $$2}'

# --- Всё в Docker ---------------------------------------------------------
up: ## Поднять базу, миграции, API и воркер в Docker
	docker compose up -d --build
	@echo "API: http://localhost:8000/health"

down: ## Остановить контейнеры (данные базы сохраняются)
	docker compose down

logs: ## Логи API и воркера
	docker compose logs -f api worker

# --- Без Docker (нужен uv и доступная база в DATABASE_URL) ------------------
install: ## Установить зависимости
	cd $(BACKEND) && uv sync

migrate: ## Применить миграции базы
	$(UV) alembic upgrade head

seed: ## Добавить издания, ленты и настройки (только недостающее)
	$(UV) python -m app.seed

reset: ## Пересоздать ЛОКАЛЬНУЮ базу с нуля: откат, миграции, seed
	@case "$$DATABASE_URL" in *supabase*) echo "reset запрещён для Supabase"; exit 1;; esac
	cd $(BACKEND) && export PYTHONPATH=. && uv run alembic downgrade base && uv run alembic upgrade head && uv run python -m app.seed

ingest: ## Собрать ленту без очереди: make ingest FEED=meduza (или FEED=all)
	$(UV) python -m app.ingest.cli $(or $(FEED),all)

api: ## Запустить API и админку (локально — вместе с воркером)
	$(UV) uvicorn app.main:app --reload --port 8000

worker: ## Запустить воркер фоновых задач
	$(UV) procrastinate -a app.workers.app.queue worker

# --- Качество --------------------------------------------------------------
test: ## Тесты (нужна база с применёнными миграциями)
	$(UV) pytest

lint: ## Проверить стиль и ошибки
	cd $(BACKEND) && uv run ruff check . && uv run ruff format --check .

fmt: ## Отформатировать код
	cd $(BACKEND) && uv run ruff check --fix . && uv run ruff format .

check: lint test ## lint + test

.PHONY: help up down logs install migrate seed reset ingest api worker test lint fmt check

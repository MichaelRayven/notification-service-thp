default:
    @just --list

# Run dev server with hot reload
dev:
    uv run fastapi dev src/app/main.py

# Run database migrations
migrate:
    uv run alembic upgrade head

# Run tests
test:
    uv run pytest tests/ -v

# Install dependencies
install:
    uv sync

# Install pre-commit hooks
hooks:
    uv run prek install

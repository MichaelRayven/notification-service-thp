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

# Build and start all containers
infra-up:
    docker compose -f infra/docker/docker-compose.local.yml up --build -d

# Stop and remove containers
infra-down:
    docker compose -f infra/docker/docker-compose.local.yml down

# Install dependencies
install:
    uv sync

# Install pre-commit hooks
hooks:
    uv run prek install

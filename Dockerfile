# Build stage
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS builder

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

WORKDIR /app

# Install dependencies first (better caching)
COPY uv.lock pyproject.toml /app/
RUN uv sync --frozen --no-install-project --no-dev

# Install the project
COPY src /app/src
RUN uv sync --frozen --no-dev

# Production stage
FROM python:3.13-slim-bookworm

WORKDIR /app

# Copy the environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application and migration scripts
COPY src /app/src
COPY alembic.ini /app/
COPY .env /app/

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app/src"

# Run migrations and start server
CMD ["sh", "-c", "alembic upgrade head && fastapi run src/app/main.py --host 0.0.0.0 --port 8000"]

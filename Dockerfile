
FROM python:3.12-slim

# Prevent Python from writing .pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_SYSTEM_PYTHON=1

# Install system-level C-compilers required by asyncpg and psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# The magic trick: Copy the ultra-fast 'uv' binary directly from Astral's official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set the working directory inside the container
WORKDIR /app

# Copy dependency files first to leverage Docker's layer caching
COPY pyproject.toml uv.lock ./

# Install dependencies blazingly fast using uv
# --frozen ensures we use the exact versions in uv.lock
# --no-dev ensures we don't install pytest or other testing tools
RUN uv sync --frozen --no-dev

# Copy the actual application code
COPY . .

# We don't set a CMD here because we will use docker-compose to tell 
# this image whether it should boot as the API server or the Celery worker.

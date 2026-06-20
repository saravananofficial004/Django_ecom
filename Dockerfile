# syntax=docker/dockerfile:1

# ============================================================================
# STAGE 1: builder — compiles dependencies into wheels.
# Has gcc/build headers that must NOT end up in the final image.
# ============================================================================
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Copy only requirements first so this layer is cached across rebuilds
# even when application code changes.
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip wheel --no-cache-dir --wheel-dir /build/wheels -r requirements.txt


# ============================================================================
# STAGE 2: runtime — minimal final image, no compiler, non-root user.
# This is the ONLY stage that ships. Talks to an external Postgres via
# DATABASE_URL — there is no database inside this image or container.
# ============================================================================
FROM python:3.12-slim AS runtime

# libpq5 = postgres client runtime lib (NOT the -dev headers needed to compile)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --gid 1000 appuser && \
    useradd --uid 1000 --gid appuser --shell /bin/bash --create-home appuser

WORKDIR /app

# Install from prebuilt wheels — no compilation needed at this stage.
COPY --from=builder /build/wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt && \
    rm -rf /wheels

# App code (copied after deps so code-only changes don't bust the dependency layer)
COPY manage.py .
COPY config/ ./config/
COPY storefront/ ./storefront/
COPY templates/ ./templates/
COPY static/ ./static/
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chmod +x /usr/local/bin/docker-entrypoint.sh && \
    mkdir -p /app/staticfiles /app/media && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

# Liveness check — hits the homepage. Requires the app to be able to reach
# its database, so this also acts as an indirect DB-connectivity check.
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/ || exit 1

ENTRYPOINT ["docker-entrypoint.sh"]

# Runs migrations + collectstatic, then starts gunicorn.
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]

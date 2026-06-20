#!/bin/sh
set -e

echo "==> Checking required environment variables..."
if [ -z "$DATABASE_URL" ]; then
  echo "ERROR: DATABASE_URL is not set."
  echo "Example: postgres://user:password@dbhost:5432/storefront"
  echo "Pass it with: docker run -e DATABASE_URL=... <image>"
  exit 1
fi

echo "==> Waiting for the database to accept connections..."
python manage.py wait_for_db

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Starting application..."
exec "$@"

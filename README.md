# Fieldnote — Django Storefront

A server-rendered Django catalog website (no API, no SPA — real HTML pages):
homepage, browsable/searchable product catalog, category pages, product
detail pages, and the built-in Django admin for managing products. Single
Docker image; talks to an **external** PostgreSQL database via `DATABASE_URL`.
No docker-compose required.

## Project layout

```
config/             Django project settings, URLs, WSGI entrypoint
storefront/          the app: models, views, admin, templates' context
  management/commands/
    seed_catalog.py   populates sample categories/products
    wait_for_db.py     blocks startup until Postgres is reachable
templates/storefront/  homepage, catalog, category, product-detail pages
static/css/            design system (single stylesheet)
Dockerfile              multi-stage build (builder -> runtime)
docker-entrypoint.sh    waits for DB, runs migrate + collectstatic, then starts gunicorn
requirements.txt
.env.example
```

## What this site has (and doesn't)

- Homepage, full catalog with search + pagination, category pages, product
  detail pages — all server-rendered HTML.
- Django admin (`/admin/`) to add/edit categories and products, including
  image upload.
- **No** shopping cart or checkout — per your request, this is a browsing
  catalog only.
- **No** database inside the container — you point it at your own Postgres
  via `DATABASE_URL`.

## Build the image

```bash
docker build -t fieldnote-storefront:1.0.0 .
```

This is a true multi-stage build: stage 1 compiles dependencies (needs
`gcc`/`libpq-dev`), stage 2 is the slim runtime image with only `libpq5`
and the prebuilt wheels — no compiler ships in the final image. Runs as a
non-root user, has a container `HEALTHCHECK`.

## Run it (single container, no compose)

You need a reachable Postgres instance first — either one you already run,
or a quick one for testing:

```bash
# Optional: a throwaway Postgres for testing, if you don't already have one
docker run -d --name fieldnote-db \
  -e POSTGRES_USER=storefront_user \
  -e POSTGRES_PASSWORD=change-me \
  -e POSTGRES_DB=storefront \
  -p 5432:5432 \
  postgres:16-alpine
```

Then run the app, pointing at that (or any) Postgres:

```bash
docker run -d \
  --name fieldnote \
  -p 8000:8000 \
  -e DATABASE_URL="postgres://storefront_user:change-me@<db-host>:5432/storefront" \
  -e DJANGO_SECRET_KEY="$(openssl rand -hex 32)" \
  -e DJANGO_DEBUG=false \
  -e DJANGO_ALLOWED_HOSTS="*" \
  fieldnote-storefront:1.0.0
```

> If your Postgres is the throwaway container above and you're on the same
> Docker host, replace `<db-host>` with the container's IP, or run both
> containers on a shared user-defined network:
> ```bash
> docker network create fieldnote-net
> docker run -d --name fieldnote-db --network fieldnote-net ... postgres:16-alpine
> docker run -d --name fieldnote --network fieldnote-net -e DATABASE_URL="postgres://storefront_user:change-me@fieldnote-db:5432/storefront" ... fieldnote-storefront:1.0.0
> ```

On startup the entrypoint script automatically:
1. Waits for the database to accept connections (up to 30s, configurable).
2. Runs `migrate`.
3. Runs `collectstatic` (CSS/JS are served directly by the app via WhiteNoise — no nginx needed).
4. Starts `gunicorn`.

Visit: **http://<host>:8000/**

## Creating an admin user and loading sample data

```bash
docker exec -it fieldnote python manage.py createsuperuser
docker exec -it fieldnote python manage.py seed_catalog   # optional sample products
```

Then log in at `http://<host>:8000/admin/` to add real categories/products
(with images).

## Pushing to a registry

```bash
docker tag fieldnote-storefront:1.0.0 <registry>/<namespace>/fieldnote-storefront:1.0.0
docker push <registry>/<namespace>/fieldnote-storefront:1.0.0
```

## Notes before real production use

- `DJANGO_SECRET_KEY` must be a real random value from a secret manager —
  never hardcoded or reused across environments.
- `DJANGO_ALLOWED_HOSTS` — lock this down to your real domain/IP instead of `*`.
- Product images uploaded via the admin are written to `/app/media` **inside
  the container**, which is ephemeral. For real production, mount a volume
  at `/app/media` or switch `MEDIA` storage to S3/object storage so uploads
  survive container restarts/redeploys.
- Static files are served by WhiteNoise directly from the app — fine for
  moderate traffic; for very high traffic, put a CDN or reverse proxy (e.g.
  nginx, Cloudflare) in front.
- Add a Postgres connection-pooler (e.g. PgBouncer) if you expect many
  concurrent gunicorn workers across multiple replicas.

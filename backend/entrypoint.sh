#!/bin/sh
set -e

# Apply database migrations on every deploy/start
python manage.py migrate --noinput

# Start the production server (Cloud Run sets $PORT)
exec gunicorn solarscan_backend.wsgi:application \
    --bind "0.0.0.0:${PORT:-8080}" \
    --workers 2 \
    --threads 4 \
    --timeout 120

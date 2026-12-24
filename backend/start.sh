#!/bin/sh
# Container start: prepare the database, then serve the API and the site.
set -e
# Without a configured secret, make one up so the default in config.py is
# never used. Sign-ins then end when the container restarts.
: "${JWT_SECRET_KEY:=$(python -c 'import secrets; print(secrets.token_urlsafe(48))')}"
export JWT_SECRET_KEY
alembic upgrade head
python -m scripts.seed_demo
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"

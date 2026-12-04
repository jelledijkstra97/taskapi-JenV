#!/bin/sh
set -eu

# APP_ENV is required.
if [ -z "${APP_ENV:-}" ]; then
  echo "ERROR: APP_ENV required. Set to local for local development or prod/acceptance for other environments" >&2
  exit 1
fi

# Install all dependencies
pip install -r ./requirements.txt

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

if [ "$APP_ENV" = "local" ]; then
  echo "Starting Flask in local debug mode on ${HOST}:${PORT}"
  exec flask --app wsgi run --debug --host "$HOST" --port "$PORT"
else
  echo "Starting app in '${APP_ENV}' mode on ${HOST}:${PORT}"
  exec gunicorn --bind "${HOST}:${PORT}" wsgi:app
fi
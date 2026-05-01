#!/bin/sh
set -e

echo "Redis ready."

if [ "$1" = "daphne" ]; then
  python manage.py migrate --noinput
  python manage.py collectstatic --noinput
fi

exec "$@"

#!/bin/sh
set -e

echo "Redis ready."

if [ "$1" = "daphne" ]; then
  python manage.py migrate --noinput
fi

exec "$@"

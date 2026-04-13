set -e

echo "Waiting for Redis..."
until redis-cli -u "$BLOG_REDIS_URL" ping 2>/dev/null | grep -q PONG; do
  sleep 1
done
echo "Redis ready."

python manage.py migrate --noinput
python manage.py collectstatic --noinput
python manage.py compilemessages --ignore=.venv || true

if [ "$BLOG_SEED_DB" = "true" ]; then
  python manage.py seed
fi

exec "$@"
#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

ENV_FILE=".env"

step() {
  echo
  echo "==> $1"
}

fail() {
  echo
  echo "ERROR: $1"
  exit 1
}

if [ ! -f "$ENV_FILE" ]; then
  fail ".env file not found"
fi

step "Checking environment variables"

set -a
source "$ENV_FILE"
set +a

REQUIRED_VARS=(
  DEBUG
  SECRET_KEY
  ALLOWED_HOSTS
  REDIS_URL
  EMAIL_BACKEND
  DEFAULT_FROM_EMAIL
)

for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    echo "Missing or empty variable: $var"
    exit 1
  fi
done

step "Creating virtual environment"
if [ ! -d "venv" ]; then
  python3 -m venv venv || fail "Failed to create virtual environment"
fi

source venv/bin/activate || fail "Failed to activate virtual environment"

step "Installing dependencies"
pip install --upgrade pip || fail "Failed to upgrade pip"
pip install -r requirements/base.txt || fail "Failed to install dependencies"

step "Running migrations"
python manage.py migrate || fail "Migration step failed"

step "Collecting static files"
python manage.py collectstatic --noinput || fail "Collectstatic step failed"

step "Compiling translation files"
python manage.py compilemessages || fail "Compilemessages step failed"

step "Creating superuser if needed"
python manage.py shell <<'PY'
from django.contrib.auth import get_user_model
User = get_user_model()

username = "admin"
email = "admin@example.com"
password = "admin12345"

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print("Superuser created")
else:
    print("Superuser already exists")
PY

step "Seeding database"
python manage.py shell <<'PY'
from django.contrib.auth import get_user_model
from faker import Faker

from apps.blog.models import Category, Tag, Post
from apps.comments.models import Comment

User = get_user_model()
fake = Faker()

users = []
for i in range(1, 6):
    username = f"user{i}"
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@example.com",
            "preferred_language": "en" if i % 3 == 1 else "ru" if i % 3 == 2 else "kk",
            "timezone": "Asia/Almaty",
        }
    )
    if created:
        user.set_password("password12345")
        user.save()
    users.append(user)

categories_data = [
    ("tech", "Technology", "Технологии", "Технология"),
    ("life", "Lifestyle", "Образ жизни", "Өмір салты"),
    ("news", "News", "Новости", "Жаңалықтар"),
]

categories = []
for slug, en, ru, kk in categories_data:
    category, _ = Category.objects.get_or_create(
        slug=slug,
        defaults={"name_en": en, "name_ru": ru, "name_kk": kk},
    )
    categories.append(category)

tags = []
for name in ["django", "python", "api", "redis", "async", "drf"]:
    tag, _ = Tag.objects.get_or_create(name=name)
    tags.append(tag)

statuses = ["draft", "published", "archived"]

for i in range(1, 21):
    slug = f"post-{i}"
    post, created = Post.objects.get_or_create(
        slug=slug,
        defaults={
            "title": f"Sample Post {i}",
            "content": fake.text(max_nb_chars=1000),
            "author": users[i % len(users)],
            "category": categories[i % len(categories)],
            "status": statuses[i % len(statuses)],
        },
    )
    if created:
        post.tags.set(tags[: (i % len(tags)) + 1])

for post in Post.objects.all():
    for i in range(3):
        Comment.objects.get_or_create(
            post=post,
            author=users[i % len(users)],
            body=fake.sentence(),
        )

print("Database seeded")
PY

step "Starting development server"

echo
echo "Project URLs:"
echo "API: http://127.0.0.1:8000/api/"
echo "Swagger UI: http://127.0.0.1:8000/api/docs/"
echo "ReDoc: http://127.0.0.1:8000/api/redoc/"
echo "Admin: http://127.0.0.1:8000/admin/"
echo
echo "Superuser credentials:"
echo "username: admin"
echo "password: admin12345"
echo

python manage.py runserver
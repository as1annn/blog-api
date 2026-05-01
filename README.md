# Blog API — HW1



---

## Основные возможности

- Кастомная модель пользователя (email как USERNAME_FIELD)
- JWT authentication (register / token / refresh)
- CRUD для постов блога
- Ограничение доступа по владельцу
- Rate limiting
- Redis caching
- Logging
- Разделённые настройки (base / local / prod)
- Разделённые requirements (base / dev / prod)
- Pub/Sub management command
- Middleware для логирования запросов

---

## Архитектура проекта

apps/
  users/     — пользователь и аутентификация
  blog/      — посты блога
  common/    — middleware, общие компоненты

settings/
  base.py
  conf.py
  env/
    local.py
    prod.py

requirements/
  base.txt
  dev.txt
  prod.txt

docs/
  erd.png

---

## Технологии

- Python 3.12
- Django
- Django REST Framework
- Simple JWT
- Redis
- SQLite (dev)
- Logging
- Rate limiting

---

## Установка и запуск

1. Клонирование репозитория

git clone <repo_url>
cd blog-api

2. Создание виртуального окружения

python -m venv .venv
source .venv/bin/activate

3. Установка зависимостей

pip install -r requirements/dev.txt

4. Применение миграций

python manage.py migrate

5. Запуск сервера

python manage.py runserver

---

## Аутентификация

Регистрация

POST /api/auth/register/

Пример:

{
  "email": "user@mail.com",
  "first_name": "User",
  "last_name": "Test",
  "password": "password123",
  "password2": "password123"
}

Получение токена

POST /api/auth/token/

Обновление токена

POST /api/auth/token/refresh/

Текущий пользователь

GET /api/auth/me/
Authorization: Bearer <access_token>

---

## Blog API

Создать пост

POST /api/posts/

Список постов

GET /api/posts/

Обновить пост

PUT /api/posts/{id}/

Удалить пост

DELETE /api/posts/{id}/

Доступ только владельцу.

---

## Кеширование

Список постов кешируется в Redis.

Инвалидация происходит при:
- создании поста
- обновлении
- удалении

---

## Rate Limiting

Ограничения:
- регистрация
- получение токена
- создание постов

---

## Логирование

- Логи записываются в папку logs/
- Debug-лог запросов включается только при DEBUG=True

---

## ERD

Схема базы данных находится в:

docs/erd.png

---

## Чек-лист HW1

- [x] Custom User Model
- [x] JWT Authentication
- [x] Blog CRUD
- [x] Ownership permissions
- [x] Logging
- [x] Redis caching
- [x] Rate limiting
- [x] Pub/Sub command
- [x] Settings split
- [x] Requirements split

---
# 1.nginx answer
curl -I <a href="http://localhost/admin/login/
# 2.cache
curl -I <a href="http://localhost/static/admin/css/base.css"
# 3.API works
curl <a href="http://localhost/api/posts/"
# 4.web nginx
docker compose stop web
curl -I <a href="http://localhost/api/posts/
docker compose start web
# 5.8000 close
# 6. Websocket
ws://localhost/ws/posts/<existing-slug>/comments/?token=<jwt>
## Автор

Aslan

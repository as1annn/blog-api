#!/usr/bin/env python
from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> None:
    """Run administrative tasks."""

    base_dir = Path(__file__).resolve().parent
    env_path = base_dir / "settings" / ".env"

    # если есть settings/.env — читаем BLOG_ENV_ID
    if env_path.exists():
        try:
            from decouple import Config, RepositoryEnv

            env_config = Config(RepositoryEnv(str(env_path)))
            env_id = env_config("BLOG_ENV_ID", default="local")
        except Exception:
            env_id = "local"
    else:
        env_id = os.environ.get("BLOG_ENV_ID", "local")

    # выбираем settings.env.local
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"settings.env.{env_id}")

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Did you activate virtualenv?"
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

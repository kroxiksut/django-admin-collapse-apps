from __future__ import annotations

import os
import sys
from pathlib import Path

import django
from django.conf import settings
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application
from wsgiref.simple_server import make_server


def configure_settings() -> None:
    if settings.configured:
        return

    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    data_dir = project_root / ".tmp"
    data_dir.mkdir(exist_ok=True)
    database_path = data_dir / "live-admin.sqlite3"

    settings.configure(
        SECRET_KEY="live-admin-secret-key",
        ROOT_URLCONF="tests.urls",
        ALLOWED_HOSTS=["127.0.0.1", "localhost", "testserver"],
        DEBUG=True,
        INSTALLED_APPS=[
            "django_admin_collapse_apps",
            "django.contrib.admin",
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "django.contrib.sessions",
            "django.contrib.messages",
            "django.contrib.staticfiles",
            "tests.test_support_app",
        ],
        MIDDLEWARE=[
            "django.middleware.security.SecurityMiddleware",
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.middleware.common.CommonMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "django.contrib.messages.middleware.MessageMiddleware",
        ],
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "APP_DIRS": True,
                "DIRS": [],
                "OPTIONS": {
                    "context_processors": [
                        "django.template.context_processors.debug",
                        "django.template.context_processors.request",
                        "django.contrib.auth.context_processors.auth",
                        "django.contrib.messages.context_processors.messages",
                    ]
                },
            }
        ],
        STATIC_URL="/static/",
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": str(database_path),
            }
        },
        USE_TZ=True,
        BASE_DIR=str(project_root),
        ADMIN_COLLAPSE_APPS=["auth", "support"],
    )
    django.setup()


def prepare_database() -> None:
    call_command("migrate", run_syncdb=True, verbosity=0)
    user_model = get_user_model()
    user_model.objects.update_or_create(
        username="admin",
        defaults={
            "email": "admin@example.com",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        },
    )
    user = user_model.objects.get(username="admin")
    user.set_password("admin")
    user.save(update_fields=["password"])


def main() -> None:
    configure_settings()
    prepare_database()
    application = StaticFilesHandler(get_wsgi_application())

    host = os.environ.get("DJANGO_ADMIN_COLLAPSE_HOST", "127.0.0.1")
    port = int(os.environ.get("DJANGO_ADMIN_COLLAPSE_PORT", "8123"))
    with make_server(host, port, application) as server:
        print(f"Serving live admin at http://{host}:{port}/admin/")
        print("Demo admin credentials: admin / admin")
        server.serve_forever()


if __name__ == "__main__":
    main()

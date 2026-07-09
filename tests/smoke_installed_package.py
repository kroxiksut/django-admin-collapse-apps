"""Smoke-check an installed django-admin-collapse-apps distribution."""

from __future__ import annotations

import pathlib
from importlib import resources

from django.conf import settings

import django_admin_collapse_apps
from django_admin_collapse_apps.conf import get_runtime_config


EXPECTED_INSTALLED_RESOURCES = (
    "py.typed",
    "templates/admin/base_site.html",
    "static/django_admin_collapse_apps/css/collapse_apps.css",
    "static/django_admin_collapse_apps/js/collapse_apps.js",
)


def _assert_installed_import() -> None:
    module_path = pathlib.Path(django_admin_collapse_apps.__file__).resolve()
    if "site-packages" not in module_path.as_posix():
        raise SystemExit(f"expected installed package import, got {module_path}")


def _assert_default_runtime_config() -> None:
    if not settings.configured:
        settings.configure()
    config = get_runtime_config()
    expected_config = {"mode": "all", "allApps": True, "appLabels": []}
    if config != expected_config:
        raise SystemExit(f"unexpected default runtime config: {config}")


def _assert_installed_resources() -> None:
    package_root = resources.files("django_admin_collapse_apps")
    missing = [
        resource_path
        for resource_path in EXPECTED_INSTALLED_RESOURCES
        if not (package_root / resource_path).is_file()
    ]
    if missing:
        raise SystemExit(f"installed package is missing resources: {missing}")


def main() -> None:
    _assert_installed_import()
    _assert_default_runtime_config()
    _assert_installed_resources()
    print(django_admin_collapse_apps.__version__)


if __name__ == "__main__":
    main()

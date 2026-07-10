import copy
import json
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, override_settings

OVERRIDE_TEMPLATES_DIR = Path(__file__).resolve().parent / "_override_templates"


def _templates_with_override_dir() -> list[dict[str, object]]:
    templates = copy.deepcopy(settings.TEMPLATES)
    templates[0]["DIRS"] = [str(OVERRIDE_TEMPLATES_DIR)]
    return templates


def _build_admin_client() -> Client:
    from django.core.management import call_command

    call_command("migrate", run_syncdb=True, verbosity=0)
    user_model = get_user_model()
    user_model.objects.filter(username="admin").delete()
    user_model.objects.create_superuser("admin", "admin@example.com", "password")

    client = Client()
    assert client.login(username="admin", password="password")
    return client


def _extract_runtime_payload(html: str) -> dict[str, object]:
    start_marker = '<script id="django-admin-collapse-apps-config" type="application/json">'
    start = html.index(start_marker) + len(start_marker)
    end = html.index("</script>", start)
    return json.loads(html[start:end])


def test_admin_index_renders_dashboard_app_list_assets_and_config() -> None:
    client = _build_admin_client()

    response = client.get("/admin/")
    html = response.content.decode("utf-8")

    assert response.status_code == 200
    assert 'id="django-admin-collapse-apps-config"' in html
    assert "/static/django_admin_collapse_apps/js/collapse_apps.js" in html
    assert 'id="nav-sidebar"' not in html
    # The dashboard container and body class the runtime keys off. Django 6.0
    # adds class="app-list" to #content-main, but every supported version marks
    # the <body> with "dashboard" - so target that instead of the 6.0-only class.
    assert 'id="content-main"' in html
    assert "dashboard" in html.split("<body", 1)[1].split(">", 1)[0]
    assert 'class="app-auth module"' in html
    assert 'class="app-support module"' in html


def test_model_changelist_renders_standard_nav_sidebar() -> None:
    client = _build_admin_client()

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")

    assert response.status_code == 200
    assert 'id="nav-sidebar"' in html
    assert 'id="nav-filter"' in html
    assert 'class="app-auth module current-app"' in html
    assert 'class="app-support module"' in html
    assert 'id="django-admin-collapse-apps-config"' in html
    assert "/static/django_admin_collapse_apps/css/collapse_apps.css" in html


def test_model_changelist_sidebar_contains_multiple_admin_apps() -> None:
    client = _build_admin_client()

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")

    assert 'title="Models in the Authentication and Authorization application"' in html
    assert 'title="Models in the Support application"' in html
    assert "/admin/support/ticket/" in html


def test_model_changelist_runtime_payload_defaults_to_all_apps() -> None:
    client = _build_admin_client()

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")

    assert _extract_runtime_payload(html) == {
        "mode": "all",
        "allApps": True,
        "appLabels": [],
    }


def test_admin_index_runtime_payload_defaults_to_all_apps() -> None:
    client = _build_admin_client()

    response = client.get("/admin/")
    html = response.content.decode("utf-8")

    assert _extract_runtime_payload(html) == {
        "mode": "all",
        "allApps": True,
        "appLabels": [],
    }


def test_admin_sidebar_is_fully_expanded_without_javascript() -> None:
    """Server-side output must not pre-collapse anything: no-JS stays usable."""
    client = _build_admin_client()

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")

    assert response.status_code == 200
    assert 'id="nav-sidebar"' in html
    # The runtime adds these markers in the browser, never on the server.
    assert "django-admin-collapse-apps__toggle" not in html
    assert "django-admin-collapse-apps__group--collapsed" not in html
    # Every app's models are present and reachable.
    assert "/admin/auth/group/" in html
    assert "/admin/support/ticket/" in html


@override_settings(ADMIN_COLLAPSE_APPS=["support"])
def test_model_changelist_runtime_payload_respects_explicit_filter() -> None:
    client = _build_admin_client()

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")

    assert 'class="app-auth module current-app"' in html
    assert 'class="app-support module"' in html
    assert _extract_runtime_payload(html) == {
        "mode": "explicit",
        "allApps": False,
        "appLabels": ["support"],
    }


@override_settings(ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE="backoffice")
def test_admin_page_renders_cookie_namespace_in_runtime_payload() -> None:
    client = _build_admin_client()

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")

    assert _extract_runtime_payload(html) == {
        "mode": "all",
        "allApps": True,
        "appLabels": [],
        "cookieNamespace": "backoffice",
    }


def test_custom_base_site_override_with_block_super_keeps_package_assets() -> None:
    # README promises that a host base_site.html override keeping {{ block.super }}
    # still gets the package assets through the inheritance chain. Verify it end
    # to end against a real project-level template override.
    with override_settings(TEMPLATES=_templates_with_override_dir()):
        client = _build_admin_client()
        response = client.get("/admin/auth/user/")
        html = response.content.decode("utf-8")

    assert response.status_code == 200
    # The override is active...
    assert '<meta name="custom-base-site-override" content="1">' in html
    # ...and the package assets survived block.super stacking.
    assert 'id="django-admin-collapse-apps-config"' in html
    assert "/static/django_admin_collapse_apps/js/collapse_apps.js" in html
    assert "/static/django_admin_collapse_apps/css/collapse_apps.css" in html

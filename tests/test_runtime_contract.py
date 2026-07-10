import json

from django.template import Context, Template
from django.test import override_settings

from django_admin_collapse_apps.conf import (
    MODE_ALL,
    MODE_EXPLICIT,
    RUNTIME_CONFIG_ELEMENT_ID,
    CollapseAppsPolicy,
    get_runtime_config,
    normalize_admin_collapse_apps,
)


def test_runtime_payload_for_all_apps_policy() -> None:
    policy = normalize_admin_collapse_apps(None)

    assert policy.as_runtime_payload() == {
        "mode": MODE_ALL,
        "allApps": True,
        "appLabels": [],
    }


def test_runtime_payload_for_explicit_policy() -> None:
    policy = CollapseAppsPolicy(mode=MODE_EXPLICIT, app_labels=("auth", "orders"))

    assert policy.as_runtime_payload() == {
        "mode": MODE_EXPLICIT,
        "allApps": False,
        "appLabels": ["auth", "orders"],
    }


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "orders"])
def test_get_runtime_config_uses_current_policy() -> None:
    assert get_runtime_config() == {
        "mode": MODE_EXPLICIT,
        "allApps": False,
        "appLabels": ["auth", "orders"],
    }


def test_get_runtime_config_omits_cookie_namespace_by_default() -> None:
    assert "cookieNamespace" not in get_runtime_config()


@override_settings(ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE="backoffice")
def test_get_runtime_config_includes_cookie_namespace_when_set() -> None:
    assert get_runtime_config() == {
        "mode": MODE_ALL,
        "allApps": True,
        "appLabels": [],
        "cookieNamespace": "backoffice",
    }


@override_settings(ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE="bad namespace!")
def test_get_runtime_config_drops_invalid_cookie_namespace() -> None:
    assert "cookieNamespace" not in get_runtime_config()


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "orders"])
def test_template_tag_renders_runtime_config_script() -> None:
    template = Template("{% load django_admin_collapse_apps %}{% collapse_apps_config_script %}")
    rendered = template.render(Context())

    assert f'id="{RUNTIME_CONFIG_ELEMENT_ID}"' in rendered
    assert 'type="application/json"' in rendered

    start = rendered.index(">") + 1
    end = rendered.rindex("</script>")
    payload = json.loads(rendered[start:end])

    assert payload == {
        "mode": MODE_EXPLICIT,
        "allApps": False,
        "appLabels": ["auth", "orders"],
    }


def test_template_tag_renders_stylesheet_tag() -> None:
    template = Template("{% load django_admin_collapse_apps %}{% collapse_apps_stylesheet %}")
    rendered = template.render(Context())

    assert rendered == '<link rel="stylesheet" href="/static/django_admin_collapse_apps/css/collapse_apps.css">'


def test_template_tag_renders_javascript_tag() -> None:
    template = Template("{% load django_admin_collapse_apps %}{% collapse_apps_javascript %}")
    rendered = template.render(Context())

    assert rendered == '<script src="/static/django_admin_collapse_apps/js/collapse_apps.js" defer></script>'


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "orders"])
def test_template_tag_renders_composite_assets_for_custom_admin_templates() -> None:
    template = Template("{% load django_admin_collapse_apps %}{% collapse_apps_assets %}")
    rendered = template.render(Context())

    assert '<link rel="stylesheet" href="/static/django_admin_collapse_apps/css/collapse_apps.css">' in rendered
    assert f'id="{RUNTIME_CONFIG_ELEMENT_ID}"' in rendered
    assert '<script src="/static/django_admin_collapse_apps/js/collapse_apps.js" defer></script>' in rendered
    assert rendered.index("collapse_apps.css") < rendered.index(RUNTIME_CONFIG_ELEMENT_ID)
    assert rendered.index(RUNTIME_CONFIG_ELEMENT_ID) < rendered.index("collapse_apps.js")


@override_settings(ADMIN_COLLAPSE_APPS="auth")
def test_template_tag_falls_back_to_all_apps_for_invalid_setting() -> None:
    template = Template("{% load django_admin_collapse_apps %}{% collapse_apps_config_script %}")
    rendered = template.render(Context())

    start = rendered.index(">") + 1
    end = rendered.rindex("</script>")
    payload = json.loads(rendered[start:end])

    assert payload == {
        "mode": MODE_ALL,
        "allApps": True,
        "appLabels": [],
    }

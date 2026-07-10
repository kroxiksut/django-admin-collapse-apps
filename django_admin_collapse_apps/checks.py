from django.apps import apps as django_apps
from django.conf import settings
from django.core.checks import Error, Warning, register

from .conf import (
    COOKIE_NAMESPACE_SETTING_NAME,
    SETTING_NAME,
    format_invalid_cookie_namespace_message,
    format_invalid_setting_message,
    format_unknown_app_labels_message,
    get_collapse_apps_policy,
    get_cookie_namespace,
)

CHECK_ID_INVALID_SETTING = "django_admin_collapse_apps.E001"
CHECK_ID_UNKNOWN_APP_LABELS = "django_admin_collapse_apps.W001"
CHECK_ID_INVALID_COOKIE_NAMESPACE = "django_admin_collapse_apps.W002"

CHECK_HINT_INVALID_SETTING = (
    "Use None, an empty list/tuple, or a list/tuple of Django app_label strings."
)
CHECK_HINT_UNKNOWN_APP_LABELS = (
    "Remove the unknown labels or add the apps to INSTALLED_APPS. Use Django "
    "app_label values (the admin URL segment), not verbose names or dotted paths."
)
CHECK_HINT_INVALID_COOKIE_NAMESPACE = (
    "Use a short token of ASCII letters, digits, hyphen, or underscore."
)


@register()
def check_admin_collapse_apps_setting(app_configs, **kwargs):  # type: ignore[no-untyped-def]
    policy = get_collapse_apps_policy()
    if policy.invalid_reason is None:
        return []

    raw_value = getattr(settings, SETTING_NAME, None)
    return [
        Error(
            format_invalid_setting_message(raw_value, policy.invalid_reason),
            hint=CHECK_HINT_INVALID_SETTING,
            obj=SETTING_NAME,
            id=CHECK_ID_INVALID_SETTING,
        )
    ]


@register()
def check_admin_collapse_apps_app_labels(app_configs, **kwargs):  # type: ignore[no-untyped-def]
    policy = get_collapse_apps_policy()
    if policy.invalid_reason is not None or policy.allows_all:
        return []

    installed_labels = {config.label for config in django_apps.get_app_configs()}
    unknown_labels = tuple(
        label for label in policy.app_labels if label not in installed_labels
    )
    if not unknown_labels:
        return []

    return [
        Warning(
            format_unknown_app_labels_message(unknown_labels),
            hint=CHECK_HINT_UNKNOWN_APP_LABELS,
            obj=SETTING_NAME,
            id=CHECK_ID_UNKNOWN_APP_LABELS,
        )
    ]


@register()
def check_admin_collapse_apps_cookie_namespace(app_configs, **kwargs):  # type: ignore[no-untyped-def]
    namespace = get_cookie_namespace()
    if namespace.invalid_reason is None:
        return []

    raw_value = getattr(settings, COOKIE_NAMESPACE_SETTING_NAME, None)
    return [
        Warning(
            format_invalid_cookie_namespace_message(
                raw_value, namespace.invalid_reason
            ),
            hint=CHECK_HINT_INVALID_COOKIE_NAMESPACE,
            obj=COOKIE_NAMESPACE_SETTING_NAME,
            id=CHECK_ID_INVALID_COOKIE_NAMESPACE,
        )
    ]

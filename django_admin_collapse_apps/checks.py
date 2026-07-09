from django.core.checks import Error, register
from django.conf import settings

from .conf import SETTING_NAME, format_invalid_setting_message, get_collapse_apps_policy

CHECK_ID_INVALID_SETTING = "django_admin_collapse_apps.E001"
CHECK_HINT_INVALID_SETTING = (
    "Use None, an empty list/tuple, or a list/tuple of Django app_label strings."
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

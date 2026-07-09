from django import template
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.html import json_script

from django_admin_collapse_apps.conf import (
    RUNTIME_CONFIG_ELEMENT_ID,
    get_runtime_config,
)

register = template.Library()


@register.simple_tag
def collapse_apps_stylesheet() -> str:
    return format_html(
        '<link rel="stylesheet" href="{}">',
        static("django_admin_collapse_apps/css/collapse_apps.css"),
    )


@register.simple_tag
def collapse_apps_config_script() -> str:
    return json_script(get_runtime_config(), RUNTIME_CONFIG_ELEMENT_ID)


@register.simple_tag
def collapse_apps_javascript() -> str:
    return format_html(
        '<script src="{}" defer></script>',
        static("django_admin_collapse_apps/js/collapse_apps.js"),
    )


@register.simple_tag
def collapse_apps_assets() -> str:
    return format_html(
        "{}\n{}\n{}",
        collapse_apps_stylesheet(),
        collapse_apps_config_script(),
        collapse_apps_javascript(),
    )

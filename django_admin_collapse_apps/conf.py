"""Configuration boundary for django-admin-collapse-apps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from django.conf import settings

SETTING_NAME: Final = "ADMIN_COLLAPSE_APPS"
RUNTIME_CONFIG_ELEMENT_ID: Final = "django-admin-collapse-apps-config"

MODE_ALL: Final = "all"
MODE_EXPLICIT: Final = "explicit"


@dataclass(frozen=True)
class CollapseAppsPolicy:
    mode: str
    app_labels: tuple[str, ...] = ()
    invalid_reason: str | None = None

    @property
    def allows_all(self) -> bool:
        return self.mode == MODE_ALL

    def allows(self, app_label: str) -> bool:
        if self.allows_all:
            return True
        return app_label in self.app_labels

    def as_runtime_payload(self) -> dict[str, object]:
        return {
            "mode": self.mode,
            "allApps": self.allows_all,
            "appLabels": list(self.app_labels),
        }


def _normalize_app_labels(raw_labels: list[object] | tuple[object, ...]) -> tuple[str, ...]:
    normalized_labels: list[str] = []
    seen_labels: set[str] = set()
    for raw_label in raw_labels:
        if not isinstance(raw_label, str):
            raise TypeError
        app_label = raw_label.strip()
        if not app_label:
            raise ValueError
        if app_label in seen_labels:
            continue
        normalized_labels.append(app_label)
        seen_labels.add(app_label)
    return tuple(normalized_labels)


def normalize_admin_collapse_apps(raw_value: object) -> CollapseAppsPolicy:
    if raw_value is None:
        return CollapseAppsPolicy(mode=MODE_ALL)

    if isinstance(raw_value, str):
        return CollapseAppsPolicy(
            mode=MODE_ALL,
            invalid_reason="Plain strings are invalid; use a list or tuple of app labels.",
        )

    if isinstance(raw_value, (list, tuple)):
        if not raw_value:
            return CollapseAppsPolicy(mode=MODE_ALL)
        try:
            app_labels = _normalize_app_labels(raw_value)
        except TypeError:
            return CollapseAppsPolicy(
                mode=MODE_ALL,
                invalid_reason="Every ADMIN_COLLAPSE_APPS item must be a string app label.",
            )
        except ValueError:
            return CollapseAppsPolicy(
                mode=MODE_ALL,
                invalid_reason="ADMIN_COLLAPSE_APPS app labels must not be empty.",
            )
        return CollapseAppsPolicy(mode=MODE_EXPLICIT, app_labels=app_labels)

    return CollapseAppsPolicy(
        mode=MODE_ALL,
        invalid_reason="Use None, an empty list/tuple, or a list/tuple of string app labels.",
    )


def get_collapse_apps_policy() -> CollapseAppsPolicy:
    raw_value = getattr(settings, SETTING_NAME, None)
    return normalize_admin_collapse_apps(raw_value)


def get_runtime_config() -> dict[str, object]:
    return get_collapse_apps_policy().as_runtime_payload()


def format_invalid_setting_message(raw_value: object, invalid_reason: str) -> str:
    return (
        f"{SETTING_NAME} is invalid: {invalid_reason} "
        f"Received {raw_value!r}. The package will fall back to enabling all sidebar apps."
    )

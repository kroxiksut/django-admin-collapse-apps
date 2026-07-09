from django.core.checks import Error, run_checks
from django.test import override_settings

from django_admin_collapse_apps.checks import (
    CHECK_HINT_INVALID_SETTING,
    CHECK_ID_INVALID_SETTING,
)
from django_admin_collapse_apps.conf import (
    MODE_ALL,
    MODE_EXPLICIT,
    CollapseAppsPolicy,
    format_invalid_setting_message,
    get_collapse_apps_policy,
    normalize_admin_collapse_apps,
)


def test_normalize_missing_value_means_all_apps() -> None:
    assert normalize_admin_collapse_apps(None) == CollapseAppsPolicy(mode=MODE_ALL)


def test_normalize_empty_list_means_all_apps() -> None:
    assert normalize_admin_collapse_apps([]) == CollapseAppsPolicy(mode=MODE_ALL)


def test_normalize_empty_tuple_means_all_apps() -> None:
    assert normalize_admin_collapse_apps(()) == CollapseAppsPolicy(mode=MODE_ALL)


def test_normalize_valid_list_returns_explicit_policy() -> None:
    policy = normalize_admin_collapse_apps(["auth", "orders"])

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders")
    assert policy.invalid_reason is None
    assert policy.allows("auth") is True
    assert policy.allows("catalog") is False


def test_normalize_valid_tuple_returns_explicit_policy() -> None:
    policy = normalize_admin_collapse_apps(("auth", "orders"))

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders")


def test_normalize_strips_explicit_app_labels() -> None:
    policy = normalize_admin_collapse_apps([" auth ", "\torders\n"])

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders")


def test_normalize_deduplicates_explicit_app_labels_preserving_order() -> None:
    policy = normalize_admin_collapse_apps(["auth", "orders", "auth", "catalog"])

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders", "catalog")


def test_empty_string_item_is_invalid_and_falls_back_to_all_apps() -> None:
    policy = normalize_admin_collapse_apps(["auth", ""])

    assert policy.mode == MODE_ALL
    assert policy.invalid_reason == "ADMIN_COLLAPSE_APPS app labels must not be empty."


def test_whitespace_only_item_is_invalid_and_falls_back_to_all_apps() -> None:
    policy = normalize_admin_collapse_apps(["auth", "   "])

    assert policy.mode == MODE_ALL
    assert policy.invalid_reason == "ADMIN_COLLAPSE_APPS app labels must not be empty."


def test_plain_string_is_invalid_and_falls_back_to_all_apps() -> None:
    policy = normalize_admin_collapse_apps("auth")

    assert policy.mode == MODE_ALL
    assert policy.invalid_reason is not None
    assert policy.allows_all is True


def test_unsupported_type_is_invalid_and_falls_back_to_all_apps() -> None:
    policy = normalize_admin_collapse_apps({"auth"})

    assert policy.mode == MODE_ALL
    assert policy.invalid_reason is not None


def test_non_string_items_are_invalid_and_fall_back_to_all_apps() -> None:
    policy = normalize_admin_collapse_apps(["auth", 5])

    assert policy.mode == MODE_ALL
    assert policy.invalid_reason is not None


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "orders"])
def test_get_collapse_apps_policy_reads_django_settings() -> None:
    policy = get_collapse_apps_policy()

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders")


@override_settings(ADMIN_COLLAPSE_APPS="auth")
def test_system_check_reports_plain_string_setting() -> None:
    errors = run_checks()

    assert errors == [
        Error(
            format_invalid_setting_message(
                "auth",
                "Plain strings are invalid; use a list or tuple of app labels.",
            ),
            hint=CHECK_HINT_INVALID_SETTING,
            obj="ADMIN_COLLAPSE_APPS",
            id=CHECK_ID_INVALID_SETTING,
        )
    ]


@override_settings(ADMIN_COLLAPSE_APPS={"auth"})
def test_system_check_reports_unsupported_setting_type() -> None:
    errors = run_checks()

    assert errors == [
        Error(
            format_invalid_setting_message(
                {"auth"},
                "Use None, an empty list/tuple, or a list/tuple of string app labels.",
            ),
            hint=CHECK_HINT_INVALID_SETTING,
            obj="ADMIN_COLLAPSE_APPS",
            id=CHECK_ID_INVALID_SETTING,
        )
    ]


@override_settings(ADMIN_COLLAPSE_APPS=["auth", " "])
def test_system_check_reports_empty_app_label_item() -> None:
    errors = run_checks()

    assert errors == [
        Error(
            format_invalid_setting_message(
                ["auth", " "],
                "ADMIN_COLLAPSE_APPS app labels must not be empty.",
            ),
            hint=CHECK_HINT_INVALID_SETTING,
            obj="ADMIN_COLLAPSE_APPS",
            id=CHECK_ID_INVALID_SETTING,
        )
    ]


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "orders"])
def test_system_check_accepts_valid_setting() -> None:
    assert run_checks() == []


@override_settings(ADMIN_COLLAPSE_APPS=[" auth ", "orders", "auth"])
def test_get_collapse_apps_policy_returns_normalized_unique_app_labels() -> None:
    policy = get_collapse_apps_policy()

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders")
    assert policy.as_runtime_payload()["appLabels"] == ["auth", "orders"]

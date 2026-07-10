from django.core.checks import Error, Warning, run_checks
from django.test import override_settings

from django_admin_collapse_apps.checks import (
    CHECK_HINT_INVALID_COOKIE_NAMESPACE,
    CHECK_HINT_INVALID_SETTING,
    CHECK_HINT_UNKNOWN_APP_LABELS,
    CHECK_ID_INVALID_COOKIE_NAMESPACE,
    CHECK_ID_INVALID_SETTING,
    CHECK_ID_UNKNOWN_APP_LABELS,
)
from django_admin_collapse_apps.conf import (
    COOKIE_NAMESPACE_SETTING_NAME,
    MODE_ALL,
    MODE_EXPLICIT,
    CollapseAppsPolicy,
    CookieNamespace,
    format_invalid_cookie_namespace_message,
    format_invalid_setting_message,
    format_unknown_app_labels_message,
    get_collapse_apps_policy,
    normalize_admin_collapse_apps,
    normalize_cookie_namespace,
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


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "support"])
def test_system_check_accepts_valid_setting() -> None:
    assert run_checks() == []


@override_settings(ADMIN_COLLAPSE_APPS=["auth", "nope", "other"])
def test_system_check_warns_about_unknown_app_labels() -> None:
    errors = run_checks()

    assert errors == [
        Warning(
            format_unknown_app_labels_message(("nope", "other")),
            hint=CHECK_HINT_UNKNOWN_APP_LABELS,
            obj="ADMIN_COLLAPSE_APPS",
            id=CHECK_ID_UNKNOWN_APP_LABELS,
        )
    ]


@override_settings(ADMIN_COLLAPSE_APPS=None)
def test_system_check_does_not_warn_about_labels_in_all_apps_mode() -> None:
    assert run_checks() == []


def test_normalize_cookie_namespace_missing_value_is_empty() -> None:
    assert normalize_cookie_namespace(None) == CookieNamespace()


def test_normalize_cookie_namespace_blank_value_is_empty() -> None:
    assert normalize_cookie_namespace("   ") == CookieNamespace()


def test_normalize_cookie_namespace_valid_token() -> None:
    namespace = normalize_cookie_namespace("  back-office_1  ")

    assert namespace == CookieNamespace(value="back-office_1")
    assert namespace.invalid_reason is None


def test_normalize_cookie_namespace_rejects_invalid_characters() -> None:
    namespace = normalize_cookie_namespace("bad namespace!")

    assert namespace.value == ""
    assert namespace.invalid_reason is not None


def test_normalize_cookie_namespace_rejects_non_string() -> None:
    namespace = normalize_cookie_namespace(42)

    assert namespace.value == ""
    assert namespace.invalid_reason is not None


@override_settings(ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE="back-office")
def test_system_check_accepts_valid_cookie_namespace() -> None:
    assert run_checks() == []


@override_settings(ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE="bad namespace!")
def test_system_check_warns_about_invalid_cookie_namespace() -> None:
    errors = run_checks()

    assert errors == [
        Warning(
            format_invalid_cookie_namespace_message(
                "bad namespace!",
                f"{COOKIE_NAMESPACE_SETTING_NAME} may only contain ASCII letters, "
                "digits, hyphen, and underscore (1-64 characters).",
            ),
            hint=CHECK_HINT_INVALID_COOKIE_NAMESPACE,
            obj=COOKIE_NAMESPACE_SETTING_NAME,
            id=CHECK_ID_INVALID_COOKIE_NAMESPACE,
        )
    ]


@override_settings(ADMIN_COLLAPSE_APPS=[" auth ", "orders", "auth"])
def test_get_collapse_apps_policy_returns_normalized_unique_app_labels() -> None:
    policy = get_collapse_apps_policy()

    assert policy.mode == MODE_EXPLICIT
    assert policy.app_labels == ("auth", "orders")
    assert policy.as_runtime_payload()["appLabels"] == ["auth", "orders"]

from django_admin_collapse_apps import __version__
from django_admin_collapse_apps.apps import DjangoAdminCollapseAppsConfig
from django_admin_collapse_apps.checks import (
    CHECK_HINT_INVALID_SETTING,
    CHECK_ID_INVALID_SETTING,
)
from django_admin_collapse_apps.conf import SETTING_NAME
from pathlib import Path


def test_package_version_exposed() -> None:
    assert __version__ == "0.1.0"


def test_app_config_metadata() -> None:
    assert DjangoAdminCollapseAppsConfig.name == "django_admin_collapse_apps"
    assert DjangoAdminCollapseAppsConfig.verbose_name == "Django Admin Collapse Apps"


def test_setting_name_constant() -> None:
    assert SETTING_NAME == "ADMIN_COLLAPSE_APPS"


def test_system_check_public_constants_are_stable() -> None:
    assert CHECK_ID_INVALID_SETTING == "django_admin_collapse_apps.E001"
    assert "Django app_label strings" in CHECK_HINT_INVALID_SETTING


def test_app_config_ready_imports_system_checks() -> None:
    app_config_source = (
        Path(__file__).resolve().parents[1]
        / "django_admin_collapse_apps"
        / "apps.py"
    ).read_text(encoding="utf-8")

    assert "def ready(self) -> None:" in app_config_source
    assert "from . import checks" in app_config_source


def test_package_ships_type_marker() -> None:
    package_root = Path(__file__).resolve().parents[1] / "django_admin_collapse_apps"

    assert (package_root / "py.typed").is_file()


def test_package_metadata_declares_typed_classifier() -> None:
    pyproject_source = (
        Path(__file__).resolve().parents[1] / "pyproject.toml"
    ).read_text(encoding="utf-8")

    assert '"Typing :: Typed"' in pyproject_source


def test_build_configuration_includes_type_marker() -> None:
    pyproject_source = (
        Path(__file__).resolve().parents[1] / "pyproject.toml"
    ).read_text(encoding="utf-8")

    assert "/django_admin_collapse_apps/py.typed" in pyproject_source


def test_sdist_includes_demo_and_public_readme_assets() -> None:
    pyproject_source = (
        Path(__file__).resolve().parents[1] / "pyproject.toml"
    ).read_text(encoding="utf-8")

    assert "[tool.hatch.build.targets.sdist]" in pyproject_source
    assert '/demo/**/*.py' in pyproject_source
    assert '/demo/**/*.md' in pyproject_source
    assert "/docs/assets/admin-sidebar-expanded.png" in pyproject_source
    assert "/docs/assets/admin-sidebar-collapsed.png" in pyproject_source
    assert "/README.ru.md" in pyproject_source
    assert "/CHANGELOG.md" in pyproject_source


def test_wheel_target_stays_limited_to_runtime_package() -> None:
    pyproject_source = (
        Path(__file__).resolve().parents[1] / "pyproject.toml"
    ).read_text(encoding="utf-8")

    assert '[tool.hatch.build.targets.wheel]' in pyproject_source
    assert 'packages = ["django_admin_collapse_apps"]' in pyproject_source


def test_sdist_target_does_not_include_debug_readme_screenshot() -> None:
    pyproject_source = (
        Path(__file__).resolve().parents[1] / "pyproject.toml"
    ).read_text(encoding="utf-8")

    assert "admin-full-debug.png" not in pyproject_source

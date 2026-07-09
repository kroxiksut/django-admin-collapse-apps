import subprocess
import sys
from pathlib import Path
import json


REPO_ROOT = Path(__file__).resolve().parents[1]
MANAGE_PY = REPO_ROOT / "demo" / "manage.py"
DEMO_RUNTIME_PROBE = REPO_ROOT / "tests" / "demo_runtime_probe.py"


def _run_demo_check(settings_module: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            str(MANAGE_PY),
            "check",
            f"--settings={settings_module}",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


def _run_demo_runtime_probe(settings_module: str) -> dict[str, object]:
    result = subprocess.run(
        [
            sys.executable,
            str(DEMO_RUNTIME_PROBE),
            settings_module,
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_demo_project_check_passes_in_all_apps_mode() -> None:
    result = _run_demo_check("demo_project.settings.all_apps")

    assert result.returncode == 0, result.stderr


def test_demo_project_check_passes_in_selected_apps_mode() -> None:
    result = _run_demo_check("demo_project.settings.selected_apps")

    assert result.returncode == 0, result.stderr


def test_demo_project_selected_apps_mode_limits_runtime_payload() -> None:
    probe = _run_demo_runtime_probe("demo_project.settings.selected_apps")

    assert probe["status_code"] == 200
    assert probe["payload"] == {
        "mode": "explicit",
        "allApps": False,
        "appLabels": ["catalog", "orders"],
    }
    assert probe["has_auth_sidebar_group"] is True
    assert probe["has_catalog_sidebar_group"] is True
    assert probe["has_orders_sidebar_group"] is True
    assert probe["has_support_sidebar_group"] is True
    assert probe["has_reports_sidebar_group"] is True


def test_demo_project_all_apps_mode_exposes_default_runtime_payload() -> None:
    probe = _run_demo_runtime_probe("demo_project.settings.all_apps")

    assert probe["status_code"] == 200
    assert probe["payload"] == {
        "mode": "all",
        "allApps": True,
        "appLabels": [],
    }
    assert probe["has_auth_sidebar_group"] is True
    assert probe["has_catalog_sidebar_group"] is True
    assert probe["has_orders_sidebar_group"] is True
    assert probe["has_support_sidebar_group"] is True
    assert probe["has_reports_sidebar_group"] is True

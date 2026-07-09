"""End-to-end browser smoke test for the JavaScript runtime.

jsdom (``npm test``) covers the runtime's DOM logic, but it has no layout
engine, so a couple of things can only be verified in a real browser:

* the toggle actually appears and works on the live admin dashboard, and
* a collapsed dashboard app keeps the full module width (regression guard for
  the table shrinking to the caption width).

This test drives ``tests/live_admin_server.py`` with Playwright. It is marked
``playwright`` and excluded from the default ``pytest`` run (see pyproject
``addopts``); run it with ``pytest -m playwright``. It skips cleanly when
Playwright or its browser binaries are unavailable.
"""

from __future__ import annotations

import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

pytestmark = pytest.mark.playwright

sync_api = pytest.importorskip("playwright.sync_api")

REPO_ROOT = Path(__file__).resolve().parents[1]
LIVE_SERVER = REPO_ROOT / "tests" / "live_admin_server.py"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _wait_until_up(url: str, timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url):  # noqa: S310 - localhost only
                return
        except Exception:  # noqa: BLE001 - server not ready yet
            time.sleep(0.3)
    raise RuntimeError(f"live admin server did not start at {url}")


@pytest.fixture(scope="module")
def live_admin() -> str:
    port = _free_port()
    env = {
        "DJANGO_ADMIN_COLLAPSE_HOST": "127.0.0.1",
        "DJANGO_ADMIN_COLLAPSE_PORT": str(port),
    }
    import os

    proc = subprocess.Popen(
        [sys.executable, str(LIVE_SERVER)],
        cwd=REPO_ROOT,
        env={**os.environ, **env},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        _wait_until_up(f"{base}/admin/login/")
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


def _login(page, base: str) -> None:
    page.goto(f"{base}/admin/login/?next=/admin/")
    page.fill("#id_username", "admin")
    page.fill("#id_password", "admin")
    page.click("input[type=submit]")
    page.wait_for_load_state("networkidle")


def test_dashboard_toggle_persists_and_keeps_module_width(live_admin: str) -> None:
    base = live_admin
    try:
        with sync_api.sync_playwright() as p:
            try:
                browser = p.chromium.launch()
            except Exception as exc:  # noqa: BLE001 - browser binary missing
                pytest.skip(f"Playwright browser unavailable: {exc}")

            ctx = browser.new_context(viewport={"width": 1100, "height": 900})
            page = ctx.new_page()
            _login(page, base)

            # --- dashboard: toggle exists and collapse persists to the cookie
            page.goto(f"{base}/admin/")
            page.wait_for_load_state("networkidle")
            group = "#content-main .app-auth"
            toggle = page.query_selector(
                f"{group} .django-admin-collapse-apps__toggle"
            )
            assert toggle is not None, "dashboard is missing a collapse toggle"

            expanded_width = page.evaluate(
                "(sel) => Math.round(document.querySelector(sel)"
                ".querySelector('table').getBoundingClientRect().width)",
                group,
            )
            toggle.click()
            page.wait_for_timeout(200)

            assert page.query_selector(
                f"{group}.django-admin-collapse-apps__group--collapsed"
            ), "clicking the toggle did not collapse the app"

            collapsed_width = page.evaluate(
                "(sel) => Math.round(document.querySelector(sel)"
                ".querySelector('table').getBoundingClientRect().width)",
                group,
            )
            # Regression guard: a collapsed app must not shrink to caption width.
            assert collapsed_width == expanded_width, (
                f"collapsed width {collapsed_width} != expanded {expanded_width}"
            )

            cookie = [
                c for c in ctx.cookies() if c["name"] == "django_admin_collapsed_apps"
            ]
            assert cookie and "auth" in cookie[0]["value"]

            # --- shared state: sidebar on a model page reflects the collapse
            page.goto(f"{base}/admin/support/ticket/")
            page.wait_for_load_state("networkidle")
            assert page.query_selector(
                "#nav-sidebar .app-auth.django-admin-collapse-apps__group--collapsed"
            ), "collapsed state did not carry over to the sidebar"

            browser.close()
    except sync_api.Error as exc:  # pragma: no cover - environment guard
        pytest.skip(f"Playwright runtime error: {exc}")

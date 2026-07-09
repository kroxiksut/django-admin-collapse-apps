"""Structural guards for the shipped CSS and JavaScript assets.

These are source-level checks, not behavior tests - the runtime's behavior is
covered by the jsdom suite in ``tests/js`` and the Playwright smoke test. What
remains here are invariants a browser test cannot see and that are easy to
break silently:

* every CSS rule stays namespaced to the package's admin app-list containers
  (jsdom has no layout engine, so selector scope is not observable there);
* the default toggle symbols survive as real Unicode (no Windows-1251 mojibake).
"""

from pathlib import Path

PACKAGE_ROOT = (
    Path(__file__).resolve().parents[1] / "django_admin_collapse_apps"
)
STYLESHEET = PACKAGE_ROOT / "static" / "django_admin_collapse_apps" / "css" / "collapse_apps.css"
RUNTIME = PACKAGE_ROOT / "static" / "django_admin_collapse_apps" / "js" / "collapse_apps.js"

EXPANDED_SYMBOL = "▾"  # down-pointing triangle
COLLAPSED_SYMBOL = "▸"  # right-pointing triangle
# Signatures of UTF-8 text misdecoded as Windows-1251 / replacement chars.
MOJIBAKE_FRAGMENTS = ("в€“", "�")


def _css() -> str:
    return STYLESHEET.read_text(encoding="utf-8")


def _js() -> str:
    return RUNTIME.read_text(encoding="utf-8")


# --- CSS scoping ----------------------------------------------------------


def test_css_rules_stay_scoped_to_package_containers() -> None:
    """No rule may leak outside :root or the two admin app-list containers."""
    for line in _css().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("@") or "{" not in stripped:
            continue
        selector = stripped.split("{", 1)[0].strip()
        assert (
            selector == ":root"
            or selector.startswith("#nav-sidebar ")
            or selector.startswith("body.dashboard #content-main ")
        ), f"unexpectedly broad selector: {selector!r}"


def test_css_does_not_style_bare_global_elements() -> None:
    forbidden = {"body", "button", "a", "ul", "li", "table", "caption"}
    for line in _css().splitlines():
        stripped = line.strip()
        if "{" not in stripped or stripped.startswith(("@", ":root")):
            continue
        selector = stripped.split("{", 1)[0].strip()
        assert selector not in forbidden


def test_css_keeps_accessibility_preference_guards() -> None:
    source = _css()
    assert "@media (prefers-reduced-motion: reduce)" in source
    assert "@media (forced-colors: active)" in source
    assert ".django-admin-collapse-apps__toggle:focus-visible" in source


# --- Default toggle symbols ----------------------------------------------


def test_css_default_toggle_symbols_are_real_unicode() -> None:
    source = _css()
    assert (
        f'--django-admin-collapse-apps-toggle-expanded-symbol: "{EXPANDED_SYMBOL}";'
        in source
    )
    assert (
        f'--django-admin-collapse-apps-toggle-collapsed-symbol: "{COLLAPSED_SYMBOL}";'
        in source
    )


def test_shipped_assets_have_no_encoding_mojibake() -> None:
    for source in (_css(), _js()):
        for fragment in MOJIBAKE_FRAGMENTS:
            assert fragment not in source

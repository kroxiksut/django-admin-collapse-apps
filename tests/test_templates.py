from pathlib import Path

from django.template import engines


def test_admin_base_site_override_is_discoverable() -> None:
    template, origin = engines["django"].engine.find_template("admin/base_site.html")

    assert template is not None
    assert origin is not None
    assert "django_admin_collapse_apps" in Path(origin.name).as_posix()


def test_namespaced_static_assets_exist() -> None:
    package_root = Path(__file__).resolve().parents[1] / "django_admin_collapse_apps" / "static" / "django_admin_collapse_apps"

    assert (package_root / "css" / "collapse_apps.css").is_file()
    assert (package_root / "js" / "collapse_apps.js").is_file()

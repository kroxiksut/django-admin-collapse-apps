"""Validate built package artifacts for release and CI checks."""

from __future__ import annotations

import argparse
import pathlib
import tarfile
import zipfile

EXPECTED_RUNTIME_MEMBERS = {
    "django_admin_collapse_apps/py.typed",
    "django_admin_collapse_apps/templates/admin/base_site.html",
    "django_admin_collapse_apps/static/django_admin_collapse_apps/css/collapse_apps.css",
    "django_admin_collapse_apps/static/django_admin_collapse_apps/js/collapse_apps.js",
}

EXPECTED_SDIST_ONLY_MEMBERS = {
    "CHANGELOG.md",
    "README.ru.md",
    "demo/README.md",
    "demo/bootstrap_demo.py",
    "demo/manage.py",
    "demo/demo_project/settings/all_apps.py",
    "demo/demo_project/settings/selected_apps.py",
    "docs/assets/admin-sidebar-expanded.png",
    "docs/assets/admin-sidebar-collapsed.png",
}

# Repo-only trees and files that must never leak into the runtime wheel. The
# wheel target is limited to the runtime package, so these act as a regression
# guard against an accidental packaging-config change re-including them.
WHEEL_FORBIDDEN_PREFIXES = (
    "demo/",
    "docs/",
    "tests/",
    ".github/",
)

WHEEL_FORBIDDEN_MEMBERS = frozenset(
    {
        "package.json",
        "package-lock.json",
    }
)


def _single_artifact(dist_dir: pathlib.Path, pattern: str) -> pathlib.Path:
    matches = sorted(dist_dir.glob(pattern))
    if len(matches) != 1:
        raise SystemExit(
            f"expected exactly one {pattern} artifact in {dist_dir}, found {len(matches)}"
        )
    return matches[0]


def _sdist_members(sdist_path: pathlib.Path) -> set[str]:
    with tarfile.open(sdist_path, "r:gz") as archive:
        return {
            member.name.split("/", 1)[1]
            for member in archive.getmembers()
            if "/" in member.name
        }


def _wheel_members(wheel_path: pathlib.Path) -> set[str]:
    with zipfile.ZipFile(wheel_path) as archive:
        return set(archive.namelist())


def verify_artifacts(dist_dir: pathlib.Path) -> None:
    wheel_path = _single_artifact(dist_dir, "*.whl")
    sdist_path = _single_artifact(dist_dir, "*.tar.gz")

    wheel_members = _wheel_members(wheel_path)
    missing_from_wheel = sorted(EXPECTED_RUNTIME_MEMBERS - wheel_members)
    if missing_from_wheel:
        raise SystemExit(f"wheel is missing expected files: {missing_from_wheel}")

    unexpected_in_wheel = sorted(
        member
        for member in wheel_members
        if member.startswith(WHEEL_FORBIDDEN_PREFIXES)
        or member in WHEEL_FORBIDDEN_MEMBERS
    )
    if unexpected_in_wheel:
        raise SystemExit(
            "wheel unexpectedly contains repo-only files: "
            f"{unexpected_in_wheel}"
        )

    sdist_members = _sdist_members(sdist_path)
    missing_from_sdist = sorted(EXPECTED_RUNTIME_MEMBERS - sdist_members)
    if missing_from_sdist:
        raise SystemExit(f"sdist is missing expected files: {missing_from_sdist}")

    missing_sdist_only_members = sorted(EXPECTED_SDIST_ONLY_MEMBERS - sdist_members)
    if missing_sdist_only_members:
        raise SystemExit(
            "sdist is missing expected demo/docs files: "
            f"{missing_sdist_only_members}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dist_dir",
        nargs="?",
        default="dist",
        type=pathlib.Path,
        help="Directory containing one wheel and one sdist artifact.",
    )
    args = parser.parse_args()
    verify_artifacts(args.dist_dir)


if __name__ == "__main__":
    main()

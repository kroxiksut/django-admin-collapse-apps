#!/usr/bin/env python
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def configure_environment() -> None:
    demo_root = Path(__file__).resolve().parent
    if str(demo_root) not in sys.path:
        sys.path.insert(0, str(demo_root))

    # Prefer an installed django_admin_collapse_apps package. Only fall back to
    # the in-repo source tree when the package is not installed, so a plain
    # checkout still runs without a build step.
    if importlib.util.find_spec("django_admin_collapse_apps") is None:
        repo_root = demo_root.parent
        if str(repo_root) not in sys.path:
            sys.path.insert(0, str(repo_root))

    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE",
        "demo_project.settings.all_apps",
    )


def main() -> None:
    configure_environment()

    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

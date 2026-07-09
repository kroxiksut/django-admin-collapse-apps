# Demo Project

This repository includes a small Django demo project for manual validation and
screenshots.

## Modes

- `demo_project.settings.all_apps` shows toggles for every eligible admin app.
- `demo_project.settings.selected_apps` restricts toggles to `catalog` and
  `orders`.

## Package vs. source

The demo prefers an **installed** `django-admin-collapse-apps` package and only
falls back to the in-repo source tree when the package is not installed. That
means you can run the demo either way:

- **Against the built package** (recommended - exercises what users install):

  ```console
  python -m build --wheel
  python -m venv .venv-demo
  .venv-demo/Scripts/python -m pip install dist/*.whl   # POSIX: .venv-demo/bin/python
  .venv-demo/Scripts/python demo/manage.py migrate --run-syncdb
  .venv-demo/Scripts/python demo/bootstrap_demo.py
  .venv-demo/Scripts/python demo/manage.py runserver
  ```

  Django is pulled in as a dependency of the wheel, so the virtualenv needs
  nothing else.

- **Against the source tree** (no build step; handy while editing the package):
  just run the commands below with your normal `python` in an environment where
  the package is *not* installed.

## Quick Start

From the repository root:

```console
python demo/manage.py migrate --run-syncdb
python demo/bootstrap_demo.py
python demo/manage.py runserver
```

The default settings module is `demo_project.settings.all_apps`.

The demo does not implement a client-facing site. Non-admin URLs are outside
this package's validation scope and do not need validation.

For manual validation, open a model changelist such as:

```text
http://127.0.0.1:8000/admin/auth/user/
```

Also check the Django Admin dashboard:

```text
http://127.0.0.1:8000/admin/
```

To use the selected-apps mode in PowerShell:

```console
$env:DJANGO_SETTINGS_MODULE = "demo_project.settings.selected_apps"
python demo/manage.py migrate --run-syncdb
python demo/bootstrap_demo.py
python demo/manage.py runserver
```

Demo admin credentials:

- username: `admin`
- password: `admin`

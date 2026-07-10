# Contributing

Thanks for considering a contribution to `django-admin-collapse-apps`.

## Scope

This package is deliberately narrow: it adds collapsible app groups to Django's
**built-in** admin sidebar without replacing it. Changes that keep that scope,
the progressive-enhancement guarantee (fully usable with no JavaScript), and the
zero-runtime-dependency policy are welcome. Larger features (server-side
persistence, replacing the sidebar, frontend frameworks) are intentionally out
of scope.

## Development setup

```console
python -m pip install -e ".[quality]"   # ruff
npm ci                                   # jsdom (dev-only)
```

## Before opening a pull request

Run the same checks CI runs:

```console
python -m ruff check .
npm run check:js
npm test
python -m pytest
python -m build
```

Optional, when touching layout/CSS or the browser runtime:

```console
python -m pip install -e ".[playwright]"
python -m playwright install chromium
python -m pytest -m playwright
```

For UI changes, also validate the demo project manually:

```console
python demo/manage.py migrate --run-syncdb
python demo/bootstrap_demo.py            # creates admin/admin superuser
python demo/manage.py runserver
```

## Guidelines

- Keep the runtime vanilla JavaScript — no jQuery, CDN assets, icon fonts, or
  network requests.
- Keep all DOM hooks, CSS classes, and cookies package-namespaced, and scope DOM
  work to `#nav-sidebar` and the dashboard `body.dashboard #content-main`.
- Preserve accessibility: real `<button>` elements, ARIA state kept in sync, a
  visible `:focus-visible` outline, and state never conveyed by color alone.
- Add or update tests for behavior changes. JavaScript behavior belongs in the
  jsdom suite (`tests/js`); Python behavior in the `pytest` suite.
- Update `CHANGELOG.md` and both READMEs (`README.md`, `README.ru.md`) when user
  facing behavior changes.

## Reporting security issues

Please do not open a public issue for a security problem. See
[`SECURITY.md`](SECURITY.md) for private reporting instructions.

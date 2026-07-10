# Changelog

All notable changes to `django-admin-collapse-apps` should be documented in
this file.

This project adheres to [Semantic Versioning](https://semver.org/).
Compatibility notes must distinguish this package's tested target matrix from
Django's separate upstream support status.

## 0.1.1 - 2026-07-10

### Added

- Optional `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE` setting that suffixes the
  collapsed-state cookie name (`django_admin_collapsed_apps_<namespace>`) so
  independent admin instances sharing one domain keep separate state.
- Django system check `django_admin_collapse_apps.W001` warning when
  `ADMIN_COLLAPSE_APPS` lists app labels that match no installed app.
- Django system check `django_admin_collapse_apps.W002` warning when
  `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE` is not a valid cookie-name token.
- `SECURITY.md` security policy, `RELEASE.md` release checklist, and
  `CONTRIBUTING.md` contributor guide.
- AI integration guides under `docs/ai/` for coding agents wiring the package
  into downstream projects.
- README section on interaction with third-party admin themes, a Troubleshooting
  section, and a CI status badge.
- `.github/dependabot.yml` for weekly GitHub Actions and npm dev-dependency
  updates.
- Version-synchronization test asserting `pyproject.toml`, `__version__`, and
  `CHANGELOG.md` agree.
- Test coverage for a host `admin/base_site.html` override that keeps
  `{{ block.super }}`, and for `staticfiles` finder discovery of the shipped
  assets.

### Changed

- `tests/verify_artifacts.py` now asserts the wheel ships none of `tests/`,
  `.github/`, `package.json`, or `package-lock.json`.
- The source distribution now also ships `package-lock.json` and the jsdom test
  suite (`tests/js/*.mjs`), so the full Python and JavaScript checks run from an
  unpacked sdist.
- CI workflow sets a least-privilege `permissions: contents: read` and caches
  pip and npm downloads.

### Known limitations

- The toggle's `aria-label` and tooltip are English-only; full localization is
  planned for a later release.

## 0.1.0 - 2026-07-09

### Added

- Initial installable Django app package with collapsible app groups for the
  standard Django Admin sidebar.
- `ADMIN_COLLAPSE_APPS` setting normalization and Django system checks for
  invalid values.
- Namespaced admin template tags, stylesheet, and vanilla JavaScript runtime.
- Cookie-backed collapsed state using `django_admin_collapsed_apps`.
- Sidebar search compatibility, missing-sidebar safe exits, and idempotent
  runtime initialization.
- Demo project covering all-app and selected-app configurations.
- Bilingual README (English `README.md` and Russian `README.ru.md`).
- CI matrix for the tested package compatibility target.
- Package artifact checks for templates, static files, and source-only demo
  documentation assets.
- Reusable local release-check runner for test, build, metadata, artifact, and
  smoke-install validation.
- UTF-8 regression coverage for the default Unicode toggle symbols.
- Quality checks for Python linting through Ruff and JavaScript syntax through
  Node's built-in checker.

### Compatibility

- Package compatibility target: Django `4.2`, `5.0`, `5.1`, `5.2`, and `6.0`.
- Package metadata declares the matching dependency bound:
  `Django>=4.2,<6.1`.
- Tested Python/Django combinations are defined in `.github/workflows/ci.yml`
  and summarized in `README.md`.
- These are package-level compatibility claims only. If any targeted Django
  branch is no longer supported upstream by Django at release time, release
  notes must say so explicitly instead of implying upstream support.

### Release Checklist

- Run `python -m pytest`.
- Run `python -m build`.
- Run `python -m twine check dist/*`.
- Run `python tests/verify_artifacts.py dist`.
- Run `python tests/release_check.py` before tagging a release.
- Smoke-install both built artifacts from outside the repository checkout.
- Confirm `README.md`, this changelog, `pyproject.toml`, and the CI matrix
  describe the same Django and Python compatibility target.

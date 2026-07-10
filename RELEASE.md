# Release checklist

Cutting a new release of `django-admin-collapse-apps` is a manual, repeatable
process. Run every command from the repository root. The project publishes to
PyPI; there is no automated publish workflow by design.

## 1. Pre-flight

- [ ] Working tree is clean and on `main` with the latest changes pulled.
- [ ] Decide the new version per [SemVer](https://semver.org/). While pre-1.0,
      breaking changes bump the minor, fixes/additions bump the patch.

## 2. Bump the version in lockstep

The version string lives in three places and they must match:

- [ ] `django_admin_collapse_apps/__init__.py` -> `__version__`
- [ ] `pyproject.toml` -> `[project] version`
- [ ] `tests/test_package.py` -> `test_package_version_exposed` assertion

## 3. Update the changelog

- [ ] Add a `## <version> - YYYY-MM-DD` section to `CHANGELOG.md` describing
      Added / Changed / Fixed / Compatibility as applicable.
- [ ] Confirm `README.md`, `README.ru.md`, `CHANGELOG.md`, `pyproject.toml`, and
      `.github/workflows/ci.yml` describe the same Django/Python support target.

## 4. Validate

- [ ] `python -m ruff check .`
- [ ] `npm ci && npm run check:js && npm test`
- [ ] `python -m pytest`
- [ ] `python -m pytest -m playwright` (optional; needs
      `pip install .[playwright]` + `playwright install chromium`)
- [ ] `python -m build`
- [ ] `python -m twine check dist/*`
- [ ] `python tests/verify_artifacts.py dist`
- [ ] `python tests/smoke_installed_package.py` (run from an empty directory)
- [ ] `python tests/release_check.py` for the full aggregated gate

## 5. Tag and publish

- [ ] Commit the version bump and changelog: `Release <version>`.
- [ ] Tag the commit: `git tag -a v<version> -m "v<version>"`.
- [ ] Push the commit and tag: `git push origin main --follow-tags`.
- [ ] Upload to PyPI: `python -m twine upload dist/*`
      (use a scoped API token; prefer TestPyPI first with
      `python -m twine upload --repository testpypi dist/*`).
- [ ] Create the GitHub release from the tag, pasting the changelog section.

## 6. Post-release

- [ ] `pip install django-admin-collapse-apps==<version>` in a clean venv and
      confirm the admin sidebar collapses in the demo project.
- [ ] Verify the PyPI project page renders `README.md` and the screenshots.

# Integration Guide (AI)

## Scope

Use this guide to wire `django-admin-collapse-apps` into a Django project. Goal:
collapsible app groups in the standard Django admin sidebar and dashboard, with
the sidebar still fully usable when JavaScript is off.

## Steps

1. Install: `pip install django-admin-collapse-apps` (from a checkout, use
   `pip install -e .`).
2. Add `django_admin_collapse_apps` to `INSTALLED_APPS`, placed **before**
   `django.contrib.admin`. That ordering lets the package's
   `admin/base_site.html` and static assets win template/static resolution.
3. Optionally configure the two settings (both optional):
   - `ADMIN_COLLAPSE_APPS` — which app groups get a toggle.
   - `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE` — isolate cookie state per admin.
4. No URLConf, no migration, no middleware are needed. The assets are injected
   through normal admin template resolution.
5. Verify with `python manage.py check` and by loading any admin page.

## `ADMIN_COLLAPSE_APPS`

Controls eligibility. Normalization rules (invalid values never raise — they
degrade to "all apps" and are flagged by a system check):

| Value | Result |
| --- | --- |
| unset / `None` / `[]` / `()` | every app group is collapsible |
| `list` / `tuple` of `app_label` strings | only those apps are collapsible |
| a plain string like `"auth"` | **invalid** — never split into characters |
| empty / whitespace-only entries, non-string items | **invalid** |

Use Django `app_label` values — the admin URL segment (`/admin/auth/user/` →
`auth`), never verbose names or dotted paths. Labels are stripped and
deduplicated (first occurrence wins).

## `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE`

Optional token matching `^[A-Za-z0-9_-]{1,64}$`. It suffixes the single state
cookie to `django_admin_collapsed_apps_<namespace>` so two admin instances on one
domain keep independent state. Invalid values fall back to the default cookie
name. This never adds a second cookie.

## Template tags (for custom admin templates)

Automatic injection works when your `admin/base_site.html` keeps
`{{ block.super }}` in `extrahead`/`extrastyle`. If your template fully owns those
blocks, load the assets explicitly:

```django
{% extends "admin/base_site.html" %}
{% load django_admin_collapse_apps %}
{% block extrahead %}{{ block.super }}{% collapse_apps_assets %}{% endblock %}
```

- `collapse_apps_assets` — stylesheet + JSON config + script together.
- `collapse_apps_stylesheet`, `collapse_apps_config_script`,
  `collapse_apps_javascript` — lower-level tags for precise block placement.

Never copy Django's full sidebar template just to enable this package.

## System checks

- `django_admin_collapse_apps.E001` — invalid `ADMIN_COLLAPSE_APPS` shape.
- `django_admin_collapse_apps.W001` — explicit app labels matching no installed
  app (the entry simply never matches a sidebar group).
- `django_admin_collapse_apps.W002` — invalid
  `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE`.

## Guardrails

- App order matters: `django_admin_collapse_apps` before `django.contrib.admin`.
- The only server → browser contract is the JSON config payload
  (`{mode, allApps, appLabels}` plus optional `cookieNamespace`). Do not add
  server-side collapsed-state storage.
- Third-party themes that replace the sidebar render a different DOM; the runtime
  finds no groups and exits quietly. It does not break the theme.

## Reference

- Human docs: [Configuration](../../README.md#configuration)
- [runtime.md](./runtime.md) · [presentation.md](./presentation.md)

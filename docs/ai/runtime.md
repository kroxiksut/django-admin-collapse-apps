# Runtime Guide (AI)

## Scope

Use this guide to understand or integrate with the browser runtime — the vanilla
ES5 script that reads the server config and enhances the sidebar DOM. Do not add
a build step, a framework, or network calls.

## Public API: `window.djangoAdminCollapseApps`

| Member | Use |
| --- | --- |
| `init(doc?)` | Discover app groups and insert toggles. Idempotent — safe to re-run after dynamic DOM changes. Returns `true` if any container was initialized. |
| `config` | The parsed runtime config: `{mode, allApps, appLabels, cookieNamespace, cookieName}`. |
| `isEligibleApp(appLabel)` | Whether a given `app_label` is eligible under the current policy. |
| `constants` | Stable hooks: `{configElementId, cookieName, dashboardAppListSelector, sidebarId}`. |

Treat `__test` as private (jsdom hooks only). Do not depend on internal state
objects (`sidebarState`, `dashboardState`, `appListStates`) or private payloads.

## What the runtime does

1. Reads the JSON config from `#django-admin-collapse-apps-config`. Missing or
   malformed config falls back to "all apps eligible".
2. Scopes itself to `#nav-sidebar` (model pages) and `body.dashboard #content-main`
   (the dashboard app list). On any other page it exits quietly. The dashboard is
   keyed off the `dashboard` body class so it works on Django 4.2 through 6.0.
3. Inserts one accessible `<button>` toggle per eligible app group, restores the
   collapsed state from the cookie, and keeps the cookie in sync on toggle.

## Cookie contract

- Name: `django_admin_collapsed_apps`, or `django_admin_collapsed_apps_<namespace>`
  when `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE` is set. Exactly one cookie.
- Value: comma-separated `app_label` values, each `encodeURIComponent`-encoded.
- Attributes: `Path=/`, `SameSite=Lax`, `Secure` on HTTPS, ~3-year `Max-Age`.
- Deleted (`Max-Age=0`) when nothing is collapsed. Malformed cookies are ignored
  safely (no collapse, no throw).
- Stores only `app_label` values — never personal data, URLs, or business data.

## DOM hooks and markers (all package-namespaced)

- Containers: `#nav-sidebar`, `body.dashboard #content-main`; search input
  `#nav-filter`.
- Idempotency/label attributes: `data-django-admin-collapse-apps-initialized`,
  `data-django-admin-collapse-apps-app-label`.
- Classes: `django-admin-collapse-apps__group` (+ `--collapsed`), `__caption`,
  `__models`, `__toggle`, and `django-admin-collapse-apps--search-active`.

## Search compatibility

Typing in `#nav-filter` reveals matches inside collapsed groups (a temporary
search-active state); clearing the filter restores the user's collapsed state
from the cookie. Keep visibility, collapse, and search as distinct concerns.

## No-JavaScript guarantee

The server never renders toggles or collapsed classes. With JavaScript disabled
the sidebar is fully expanded and every model link is reachable. Never pre-collapse
on the server.

## Guardrails

- Keep the runtime vanilla and idempotent; scope all DOM work to the two
  containers above. Never touch unrelated sidebar content.
- Hide only the current app's model list, never other sidebar items.
- Accessibility: keep `aria-expanded`/`aria-controls`/`aria-label` in sync with
  the collapsed state; the toggle must be a real `<button>` with a visible
  `:focus-visible` outline.
- Cookie/storage access must tolerate failures without breaking the toggle.

## Reference

- Human docs: [How it works](../../README.md#how-it-works)
- [integration.md](./integration.md) · [presentation.md](./presentation.md)

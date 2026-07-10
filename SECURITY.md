# Security Policy

## Supported versions

`django-admin-collapse-apps` follows [Semantic Versioning](https://semver.org/).
Security fixes are released for the latest published `0.x` line. There is no
long-term-support branch while the project is pre-1.0.

| Version | Supported |
| --- | --- |
| latest `0.1.x` | ✅ |
| older releases | ❌ (upgrade to the latest `0.1.x`) |

## Reporting a vulnerability

Please report suspected vulnerabilities **privately** — do not open a public
issue for a security problem.

- Preferred: open a [GitHub private security advisory](https://github.com/kroxiksut/django-admin-collapse-apps/security/advisories/new).
- Alternatively, email the maintainer at `fmalkov91@gmail.com` with:
  - a description of the issue and its impact,
  - reproduction steps or a proof of concept,
  - affected version(s) and environment (Django and Python versions).

You can expect an acknowledgement within **7 days**. Once a fix is available we
will coordinate a disclosure timeline with you and credit you in the release
notes unless you prefer to stay anonymous.

## Scope and threat model

This package adds a client-side collapse control to Django's built-in admin
sidebar. It intentionally has a small attack surface:

- **No server-side persistence.** Collapsed state lives only in one client
  cookie (`django_admin_collapsed_apps`, optionally namespaced), which stores
  only Django `app_label` values. The cookie is `SameSite=Lax` and gains
  `Secure` over HTTPS.
- **No network requests and no third-party frontend dependencies.** The runtime
  is vanilla JavaScript with no CDN assets, icon fonts, or jQuery.
- **Safe degradation.** Invalid settings never raise at request time; they are
  surfaced through Django's system-check framework and fall back to safe
  defaults.

Because the runtime reads a cookie and a server-rendered JSON config element,
reports about cookie handling, config parsing, DOM injection, or the system
checks are in scope. General Django admin hardening (authentication, session
management, CSRF) is Django's responsibility, not this package's.

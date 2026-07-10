# AI Integration Guides: django-admin-collapse-apps

This folder contains AI-facing integration instructions for
`django-admin-collapse-apps` — concise, imperative guidance written for an AI
coding agent that is wiring the package into a **downstream Django project**.

These documents are intentionally **English-only** to keep prompts, keywords, and
integration contracts consistent for AI tooling. The human documentation is
bilingual ([English](../../README.md) / [Russian](../../README.ru.md)); these
guides are not translated.

## What this package does

It adds a collapse/expand toggle to each app group in Django's **built-in** admin
sidebar (and the dashboard app list) — without replacing that sidebar. Server
side is deliberately tiny: a setting is normalized into a JSON payload, a vanilla
JavaScript runtime reads it and enhances the DOM. With no JavaScript the sidebar
stays fully expanded and usable.

## How to connect these to a modern AI

These are plain Markdown files, so any current AI assistant can consume them.
Pick whichever path fits your tool:

- **Claude Code / Codex / other terminal agents** — point the agent at this
  folder: *"Read `docs/ai/` before integrating django-admin-collapse-apps."* Or
  copy the relevant guide into your repo and reference it from your project's
  `AGENTS.md` / `CLAUDE.md`.
- **Cursor / Windsurf / Copilot (IDE agents)** — add a rule in
  `.cursor/rules` / `.windsurfrules` / `.github/copilot-instructions.md` such as
  *"When touching the admin sidebar collapse control, follow `docs/ai/*.md`."*
  Keep the files in the workspace so the agent can open them on demand.
- **Chat assistants (Claude.ai, ChatGPT, Gemini)** — paste the specific guide
  (for example [integration.md](./integration.md)) into the conversation as
  context, then ask for the change. Each guide is short enough to fit in one
  prompt.
- **Retrieval / RAG setups** — index this folder. The guides are self-contained
  and cross-linked, so a single retrieved file is usually enough for one task.

For a downstream project, the simplest durable setup is to add one line to your
own `AGENTS.md`/`CLAUDE.md`:

```text
For the admin sidebar collapse control, follow the package guides in docs/ai/
(or the installed package's documentation). Enhance the built-in sidebar only;
never replace it, and keep the no-JavaScript sidebar fully usable.
```

These guides are **opt-in context, not auto-loaded directives.** They never
override your project's own `AGENTS.md`/`CLAUDE.md` — they describe how to use the
package correctly.

## Hard rules an agent must not break

- **Enhance, never replace.** Do not replace Django's admin sidebar or copy
  `admin/base.html`. The package only injects assets via `block.super`.
- **No frontend dependencies.** Runtime JavaScript is vanilla ES5, zero deps —
  no jQuery, CDN assets, icon fonts, or network requests.
- **No server-side state.** Collapsed state lives in exactly one client cookie,
  `django_admin_collapsed_apps` (optionally suffixed via
  `ADMIN_COLLAPSE_APPS_COOKIE_NAMESPACE`), storing only Django `app_label`
  values. Do not add database or per-user persistence.
- **Use Django `app_label` values only** for targeting and persistence — never
  verbose names or dotted import paths.
- **Namespace everything.** All DOM hooks, CSS classes, and the cookie are
  package-namespaced. Scope DOM and CSS work to `#nav-sidebar` and the dashboard
  `body.dashboard #content-main` only.
- **Accessibility is non-negotiable.** Real `<button>` elements;
  `aria-expanded`/`aria-controls`/`aria-label` kept in sync; a visible
  `:focus-visible` outline; state never conveyed by color alone.
- **Degrade safely.** Invalid settings and malformed cookies never raise — they
  fall back to safe defaults and (for settings) surface via system checks.

## Quality gates

This package does not use a type checker yet (pyright is aspirational). The real
gates are:

```console
python -m ruff check .        # lint (E4/E7/E9/F only)
npm run check:js              # node --check on the runtime
npm test                      # jsdom behavior suite
python -m pytest              # Python behavior suite
```

## Documents

- [integration.md](./integration.md) — install, app order, settings, template
  tags, custom `base_site.html`, and system checks.
- [presentation.md](./presentation.md) — change the toggle's appearance safely
  through documented CSS variables.
- [runtime.md](./runtime.md) — the browser runtime, `window.djangoAdminCollapseApps`,
  the cookie contract, DOM scoping, and search compatibility.

## See also

- Human docs: [English](../../README.md) · [Russian](../../README.ru.md)
- [Changelog](../../CHANGELOG.md)

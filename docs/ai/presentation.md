# Presentation Guide (AI)

## Scope

Use this guide to change the toggle's appearance and placement. The rule is
simple: **appearance is customized through documented CSS variables**, never by
editing the shipped stylesheet, adding new classes client-side, or styling global
elements.

## Where to make changes

Override the package's CSS custom properties in your own admin stylesheet, loaded
**after** the package stylesheet (for example via an `extrastyle` block or the
admin's `extra_css`). Do not edit `collapse_apps.css` in place.

```css
:root {
    --django-admin-collapse-apps-toggle-color: currentColor;
    --django-admin-collapse-apps-toggle-expanded-symbol: "▾";
    --django-admin-collapse-apps-toggle-collapsed-symbol: "▸";
    --django-admin-collapse-apps-toggle-focus-ring: currentColor;
    --django-admin-collapse-apps-toggle-focus-ring-width: 2px;
    --django-admin-collapse-apps-toggle-focus-ring-offset: 2px;
    --django-admin-collapse-apps-toggle-float: right;
    --django-admin-collapse-apps-toggle-margin-inline-start: 0.5rem;
    --django-admin-collapse-apps-toggle-margin-inline-end: 0;
}
```

Example — ASCII symbols and a left-side toggle:

```css
:root {
    --django-admin-collapse-apps-toggle-expanded-symbol: "v";
    --django-admin-collapse-apps-toggle-collapsed-symbol: ">";
    --django-admin-collapse-apps-toggle-float: left;
    --django-admin-collapse-apps-toggle-margin-inline-start: 0;
    --django-admin-collapse-apps-toggle-margin-inline-end: 0.35rem;
}
```

## What is configurable

- **Glyphs** — expanded/collapsed symbols (any CSS `content` string). The visible
  control is a symbol; the accessible label is separate (see below).
- **Color** — toggle color (defaults to `currentColor`, so it follows the admin
  theme, including dark mode).
- **Focus ring** — color, width, offset.
- **Placement** — float side and inline margins.

## Guardrails

- The stylesheet is scoped to `#nav-sidebar`, `body.dashboard #content-main`, and
  package-owned classes. Keep any overrides within that scope; never style bare
  `body`, `a`, `button`, `table`, or `caption`.
- The default glyphs are real Unicode (`▾` / `▸`). Preserve UTF-8; do not let them
  become mojibake.
- Presentation guards must survive: the stylesheet honors
  `prefers-reduced-motion` and `forced-colors`. Do not remove those.
- State is not conveyed by color alone — the glyph and `aria-expanded` carry it.
  Do not make color the only differentiator.
- The `aria-label`/tooltip text is currently English-only ("Expand …" /
  "Collapse …"); it is not a CSS concern and is not yet localizable.

## Reference

- Human docs: [Customizing the toggle](../../README.md#customizing-the-toggle)
- [runtime.md](./runtime.md)

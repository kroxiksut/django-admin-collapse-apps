// Shared jsdom fixture for exercising the collapse_apps.js runtime.
//
// Builds an admin-like DOM (a sidebar and/or a dashboard app list) whose
// markup mirrors Django's `nav_sidebar.html` and `app_list.html`, then loads
// the real runtime into that window so tests drive the shipped code directly.

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { JSDOM } from "jsdom";

const HERE = dirname(fileURLToPath(import.meta.url));
const RUNTIME_PATH = join(
  HERE,
  "..",
  "..",
  "django_admin_collapse_apps",
  "static",
  "django_admin_collapse_apps",
  "js",
  "collapse_apps.js",
);

const RUNTIME_SOURCE = readFileSync(RUNTIME_PATH, "utf-8");

export const CONFIG_ELEMENT_ID = "django-admin-collapse-apps-config";
export const COOKIE_NAME = "django_admin_collapsed_apps";
export const GROUP_COLLAPSED_CLASS = "django-admin-collapse-apps__group--collapsed";
export const TOGGLE_CLASS = "django-admin-collapse-apps__toggle";

// One app module, faithful to admin/app_list.html: a <table> with a caption
// link and loose <tr> model rows. Django 5.2+ adds a visually-hidden <thead>;
// 4.2-5.1 omit it. Either way the loose rows land in the implicit <tbody> the
// runtime targets via table.tBodies[0], so `withThead` lets tests cover both.
function appModule({ label, title, models }, withThead = true) {
  const rows = models
    .map(
      (name) =>
        `<tr class="model-${name.toLowerCase()}">` +
        `<th scope="row"><a href="/admin/${label}/${name.toLowerCase()}/">${name}</a></th>` +
        `<td><a class="addlink" href="/admin/${label}/${name.toLowerCase()}/add/">Add</a></td>` +
        `<td><a class="changelink" href="/admin/${label}/${name.toLowerCase()}/">Change</a></td>` +
        `</tr>`,
    )
    .join("");
  const thead = withThead
    ? `<thead class="visually-hidden"><tr><th>Model name</th><th>Add</th><th>Change</th></tr></thead>`
    : "";
  return (
    `<div class="app-${label} module">` +
    `<table>` +
    `<caption><a href="/admin/${label}/" class="section" ` +
    `title="Models in the ${title} application">${title}</a></caption>` +
    thead +
    rows +
    `</table>` +
    `</div>`
  );
}

function configScript(config) {
  return (
    `<script id="${CONFIG_ELEMENT_ID}" type="application/json">` +
    `${JSON.stringify(config)}</script>`
  );
}

function sidebar(apps, withThead) {
  return (
    `<nav id="nav-sidebar" aria-label="Sidebar">` +
    `<input type="text" id="nav-filter" placeholder="Filter">` +
    apps.map((app) => appModule(app, withThead)).join("") +
    `</nav>`
  );
}

// #content-main carries no "app-list" class before Django 6.0; the runtime
// keys off the "dashboard" <body> class instead, so the fixture omits it.
function dashboard(apps, withThead) {
  return (
    `<div id="content-main">` +
    apps.map((app) => appModule(app, withThead)).join("") +
    `</div>`
  );
}

export const SAMPLE_APPS = [
  { label: "auth", title: "Authentication and Authorization", models: ["User", "Group"] },
  { label: "support", title: "Support", models: ["Ticket"] },
  { label: "catalog", title: "Catalog", models: ["Product", "Category"] },
];

/**
 * Build a jsdom window with the runtime loaded.
 *
 * @param {object} opts
 * @param {Array}  opts.apps      app descriptors (default SAMPLE_APPS)
 * @param {object} opts.config    runtime config payload (default all-apps)
 * @param {boolean} opts.withSidebar   include #nav-sidebar (default true)
 * @param {boolean} opts.withDashboard include the dashboard #content-main (default true)
 * @param {boolean} opts.withThead     render app tables with the 5.2+ <thead> (default true)
 * @param {string} opts.cookie    document.cookie seeded before the runtime loads
 * @param {boolean} opts.autoload eval the runtime immediately (default true)
 */
export function buildFixture(opts = {}) {
  const {
    apps = SAMPLE_APPS,
    config = { mode: "all", allApps: true, appLabels: [] },
    withSidebar = true,
    withDashboard = true,
    withThead = true,
    cookie = null,
    autoload = true,
  } = opts;

  const body =
    (withSidebar ? sidebar(apps, withThead) : "") +
    (withDashboard ? dashboard(apps, withThead) : "");
  const html =
    `<!doctype html><html><head>${configScript(config)}</head>` +
    `<body class="dashboard">${body}</body></html>`;

  const dom = new JSDOM(html, {
    url: "http://localhost/admin/",
    runScripts: "outside-only",
    pretendToBeVisual: true,
  });
  const { window } = dom;

  if (cookie !== null) {
    window.document.cookie = cookie;
  }

  let runtime = null;
  if (autoload) {
    runtime = load(window);
  }

  return { dom, window, document: window.document, load: () => load(window), get runtime() {
    return window.djangoAdminCollapseApps;
  } };
}

function load(window) {
  window.eval(RUNTIME_SOURCE);
  const runtime = window.djangoAdminCollapseApps;
  // On a real page the IIFE calls start() on DOMContentLoaded/ready. Under
  // jsdom the document is still "loading" at eval time, so trigger the same
  // entry point explicitly. init() is idempotent, so this never double-runs.
  runtime.init(window.document);
  return runtime;
}

export function queryToggles(root) {
  return Array.from(root.querySelectorAll(`.${TOGGLE_CLASS}`));
}

export function appGroup(root, label) {
  return root.querySelector(`.app-${label}`);
}

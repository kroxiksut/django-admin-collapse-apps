// Behavioral tests for the shipped collapse_apps.js runtime, driven through a
// jsdom DOM that mirrors Django's admin sidebar and dashboard app list.

import { test } from "node:test";
import assert from "node:assert/strict";

import {
  buildFixture,
  queryToggles,
  appGroup,
  COOKIE_NAME,
  GROUP_COLLAPSED_CLASS,
  TOGGLE_CLASS,
} from "./dom-fixture.mjs";

function toggleIn(root, label) {
  return appGroup(root, label).querySelector(`.${TOGGLE_CLASS}`);
}

function modelsIn(root, label) {
  return appGroup(root, label).querySelector(
    ".django-admin-collapse-apps__models",
  );
}

function isCollapsed(root, label) {
  return appGroup(root, label).classList.contains(GROUP_COLLAPSED_CLASS);
}

function cookiePairs(window) {
  return window.document.cookie;
}

// --- toggle insertion -----------------------------------------------------

test("inserts a toggle button for every eligible app in both containers", () => {
  const { document } = buildFixture();
  const sidebar = document.getElementById("nav-sidebar");
  const dashboard = document.querySelector("#content-main");

  assert.equal(queryToggles(sidebar).length, 3);
  assert.equal(queryToggles(dashboard).length, 3);
});

test("toggle button carries button + ARIA semantics", () => {
  const { document } = buildFixture();
  const dashboard = document.querySelector("#content-main");
  const button = toggleIn(dashboard, "auth");
  const models = modelsIn(dashboard, "auth");

  assert.equal(button.tagName, "BUTTON");
  assert.equal(button.getAttribute("type"), "button");
  assert.equal(button.getAttribute("aria-controls"), models.id);
  assert.equal(button.getAttribute("aria-expanded"), "true");
  assert.match(button.getAttribute("aria-label"), /^Collapse /);
});

test("server-rendered DOM stays fully expanded until the runtime runs", () => {
  // autoload:false leaves the DOM exactly as the server sent it.
  const { document, load } = buildFixture({ autoload: false });
  const dashboard = document.querySelector("#content-main");
  assert.equal(queryToggles(dashboard).length, 0);
  assert.equal(document.querySelector(`.${GROUP_COLLAPSED_CLASS}`), null);

  load();
  assert.equal(queryToggles(dashboard).length, 3);
});

test("works on pre-6.0 dashboard markup (no app-list class, no <thead>)", () => {
  // Django 4.2-5.1 render #content-main without the "app-list" class and app
  // tables without the visually-hidden <thead>. The runtime keys off the
  // "dashboard" body class and table.tBodies[0], so both must still work.
  const { document } = buildFixture({ withSidebar: false, withThead: false });
  const dashboard = document.querySelector("#content-main");

  assert.equal(queryToggles(dashboard).length, 3);

  const button = toggleIn(dashboard, "auth");
  button.click();
  assert.ok(isCollapsed(dashboard, "auth"));
  assert.equal(modelsIn(dashboard, "auth").hidden, true);
});

// --- collapse / expand ----------------------------------------------------

test("clicking a toggle collapses the app and hides its models", () => {
  const { window, document } = buildFixture();
  const dashboard = document.querySelector("#content-main");
  const button = toggleIn(dashboard, "auth");

  button.click();

  assert.ok(isCollapsed(dashboard, "auth"));
  assert.equal(modelsIn(dashboard, "auth").hidden, true);
  assert.equal(button.getAttribute("aria-expanded"), "false");
  assert.match(button.getAttribute("aria-label"), /^Expand /);
  assert.equal(cookiePairs(window), `${COOKIE_NAME}=auth`);
});

test("clicking a collapsed toggle expands it again and clears the cookie", () => {
  const { window, document } = buildFixture();
  const dashboard = document.querySelector("#content-main");
  const button = toggleIn(dashboard, "auth");

  button.click();
  button.click();

  assert.equal(isCollapsed(dashboard, "auth"), false);
  assert.equal(modelsIn(dashboard, "auth").hidden, false);
  assert.equal(button.getAttribute("aria-expanded"), "true");
  assert.equal(cookiePairs(window).includes("auth"), false);
});

// --- persistence / shared state ------------------------------------------

test("restores collapsed state from an existing cookie on load", () => {
  const { document } = buildFixture({ cookie: `${COOKIE_NAME}=auth` });
  const sidebar = document.getElementById("nav-sidebar");
  const dashboard = document.querySelector("#content-main");

  // Same cookie drives both the sidebar and the dashboard: collapsing an app
  // in one place is reflected everywhere on the next page load.
  assert.ok(isCollapsed(sidebar, "auth"));
  assert.ok(isCollapsed(dashboard, "auth"));
  assert.equal(isCollapsed(sidebar, "support"), false);
});

test("collapsing on the dashboard writes a cookie a later page can restore", () => {
  const first = buildFixture({ withSidebar: false });
  const dashboard = first.document.querySelector("#content-main");
  toggleIn(dashboard, "support").click();
  assert.equal(cookiePairs(first.window), `${COOKIE_NAME}=support`);

  // Simulate the next request: a fresh document carrying that cookie.
  const second = buildFixture({ cookie: `${COOKIE_NAME}=support` });
  assert.ok(isCollapsed(second.document.getElementById("nav-sidebar"), "support"));
});

// --- cookie namespace -----------------------------------------------------

test("cookie namespace suffixes the cookie name for reads and writes", () => {
  const config = {
    mode: "all",
    allApps: true,
    appLabels: [],
    cookieNamespace: "backoffice",
  };
  const namespacedName = `${COOKIE_NAME}_backoffice`;

  const first = buildFixture({ config, withSidebar: false });
  assert.equal(first.runtime.config.cookieName, namespacedName);

  const dashboard = first.document.querySelector("#content-main");
  toggleIn(dashboard, "support").click();
  assert.equal(cookiePairs(first.window), `${namespacedName}=support`);

  // A later page carrying the namespaced cookie restores that state.
  const second = buildFixture({ config, cookie: `${namespacedName}=support` });
  assert.ok(isCollapsed(second.document.getElementById("nav-sidebar"), "support"));
});

test("cookie namespace isolates state from the default cookie name", () => {
  const config = {
    mode: "all",
    allApps: true,
    appLabels: [],
    cookieNamespace: "backoffice",
  };
  // A cookie under the un-namespaced name must not leak into a namespaced admin.
  const { document } = buildFixture({ config, cookie: `${COOKIE_NAME}=auth` });

  assert.equal(isCollapsed(document.getElementById("nav-sidebar"), "auth"), false);
});

test("invalid cookie namespace falls back to the default cookie name", () => {
  const config = {
    mode: "all",
    allApps: true,
    appLabels: [],
    cookieNamespace: "bad namespace!",
  };
  const { runtime } = buildFixture({ config, withSidebar: false });

  assert.equal(runtime.config.cookieName, COOKIE_NAME);
  assert.equal(runtime.__test.resolveCookieName("bad namespace!"), COOKIE_NAME);
  assert.equal(runtime.__test.resolveCookieName("ok_1"), `${COOKIE_NAME}_ok_1`);
});

// --- eligibility ----------------------------------------------------------

test("explicit mode only toggles the configured app labels", () => {
  const { document } = buildFixture({
    config: { mode: "explicit", allApps: false, appLabels: ["support"] },
  });
  const dashboard = document.querySelector("#content-main");

  assert.ok(toggleIn(dashboard, "support"));
  assert.equal(toggleIn(dashboard, "auth"), null);
  assert.equal(toggleIn(dashboard, "catalog"), null);
  assert.equal(queryToggles(dashboard).length, 1);
});

// --- safe degradation -----------------------------------------------------

test("malformed cookie is ignored without collapsing or throwing", () => {
  const { document } = buildFixture({ cookie: `${COOKIE_NAME}=%%bad,,,,` });
  const dashboard = document.querySelector("#content-main");

  assert.equal(document.querySelector(`.${GROUP_COLLAPSED_CLASS}`), null);
  assert.equal(queryToggles(dashboard).length, 3);
});

test("missing app list containers degrade to a no-op", () => {
  const { runtime } = buildFixture({ withSidebar: false, withDashboard: false });
  // Nothing to initialize, but the runtime still exposes its API cleanly.
  assert.equal(typeof runtime.init, "function");
  assert.equal(runtime.init(), false);
});

// --- idempotency ----------------------------------------------------------

test("re-running init does not double-insert toggles", () => {
  const { runtime, document } = buildFixture();
  const dashboard = document.querySelector("#content-main");

  const before = queryToggles(dashboard).length;
  const again = runtime.init(document);

  assert.equal(again, false);
  assert.equal(queryToggles(dashboard).length, before);
});

// --- search compatibility -------------------------------------------------

test("search reveals collapsed matches, then restores collapsed state", () => {
  const { window, document } = buildFixture({ cookie: `${COOKIE_NAME}=auth` });
  const sidebar = document.getElementById("nav-sidebar");
  const filter = document.getElementById("nav-filter");
  assert.ok(isCollapsed(sidebar, "auth"));

  // Typing a query must surface everything so matches inside collapsed groups
  // are reachable.
  filter.value = "user";
  filter.dispatchEvent(new window.Event("input"));
  assert.equal(isCollapsed(sidebar, "auth"), false);
  assert.equal(modelsIn(sidebar, "auth").hidden, false);

  // Clearing the query restores the user's collapsed state from the cookie.
  filter.value = "";
  filter.dispatchEvent(new window.Event("input"));
  assert.ok(isCollapsed(sidebar, "auth"));
});

// --- pure helpers ---------------------------------------------------------

test("__test helpers parse, dedupe and encode collapsed labels", () => {
  const { runtime } = buildFixture({ withSidebar: false, withDashboard: false });
  const t = runtime.__test;

  assert.equal(
    t.deriveAppLabel({ className: "app-orders module current-app" }),
    "orders",
  );
  // Spread into a test-realm array: the runtime builds the array inside the
  // jsdom window realm, so a bare deepStrictEqual would fail on prototypes.
  assert.deepEqual(
    [...t.parseCollapsedAppLabels({ cookie: `${COOKIE_NAME}=auth,auth,%%bad,support` })],
    ["auth", "support"],
  );
  assert.equal(
    t.encodeCollapsedAppLabels(["auth", "support"]),
    "auth,support",
  );
});

test("__test buildCookieString uses SameSite=Lax and omits Secure over http", () => {
  const { runtime } = buildFixture({ withSidebar: false, withDashboard: false });
  const t = runtime.__test;

  const httpDoc = { location: { protocol: "http:" } };
  const set = t.buildCookieString(httpDoc, ["auth"]);
  assert.match(set, /^django_admin_collapsed_apps=auth;/);
  assert.match(set, /Max-Age=\d+/);
  assert.match(set, /SameSite=Lax/);
  assert.equal(/Secure/.test(set), false);

  const httpsDoc = { location: { protocol: "https:" } };
  assert.match(t.buildCookieString(httpsDoc, ["auth"]), /; Secure/);

  // No labels means an immediate expiry (Max-Age=0).
  assert.match(t.buildCookieString(httpDoc, []), /Max-Age=0/);
});

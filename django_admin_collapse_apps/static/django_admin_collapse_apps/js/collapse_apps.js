(function () {
  "use strict";

  var NAMESPACE = "djangoAdminCollapseApps";
  var CONFIG_ELEMENT_ID = "django-admin-collapse-apps-config";
  var COOKIE_NAME = "django_admin_collapsed_apps";
  var COOKIE_MAX_AGE = 94608000;
  var SIDEBAR_ID = "nav-sidebar";
  // The admin dashboard marks its <body> with the "dashboard" class on every
  // supported Django version, while the #content-main "app-list" class only
  // exists on Django 6.0+. Target the body class so the dashboard app list is
  // discovered on Django 4.2 through 6.0 alike.
  var DASHBOARD_APP_LIST_SELECTOR = "body.dashboard #content-main";
  var NAV_FILTER_ID = "nav-filter";
  var INITIALIZED_ATTR = "data-django-admin-collapse-apps-initialized";
  var APP_LABEL_ATTR = "data-django-admin-collapse-apps-app-label";
  var GROUP_CLASS = "django-admin-collapse-apps__group";
  var GROUP_COLLAPSED_CLASS = "django-admin-collapse-apps__group--collapsed";
  var CAPTION_CLASS = "django-admin-collapse-apps__caption";
  var MODELS_CLASS = "django-admin-collapse-apps__models";
  var TOGGLE_CLASS = "django-admin-collapse-apps__toggle";
  var SEARCH_ACTIVE_CLASS = "django-admin-collapse-apps--search-active";
  var COOKIE_NAMESPACE_PATTERN = /^[A-Za-z0-9_-]{1,64}$/;
  var globalState = window[NAMESPACE] || {};

  function resolveCookieName(namespace) {
    if (typeof namespace === "string" && COOKIE_NAMESPACE_PATTERN.test(namespace)) {
      return COOKIE_NAME + "_" + namespace;
    }
    return COOKIE_NAME;
  }

  function defaultConfig() {
    return {
      mode: "all",
      allApps: true,
      appLabels: [],
      cookieNamespace: "",
      cookieName: COOKIE_NAME,
    };
  }

  function parseRuntimeConfig() {
    var element = document.getElementById(CONFIG_ELEMENT_ID);
    if (!element || !element.textContent) {
      return defaultConfig();
    }

    try {
      var parsed = JSON.parse(element.textContent);
      if (!parsed || typeof parsed !== "object") {
        return defaultConfig();
      }

      var namespace = typeof parsed.cookieNamespace === "string"
        && COOKIE_NAMESPACE_PATTERN.test(parsed.cookieNamespace)
        ? parsed.cookieNamespace
        : "";

      return {
        mode: parsed.mode === "explicit" ? "explicit" : "all",
        allApps: parsed.allApps !== false,
        appLabels: Array.isArray(parsed.appLabels) ? parsed.appLabels.filter(function (item) {
          return typeof item === "string";
        }) : [],
        cookieNamespace: namespace,
        cookieName: resolveCookieName(namespace),
      };
    } catch (error) {
      return defaultConfig();
    }
  }

  function isEligibleApp(config, appLabel) {
    if (!appLabel) {
      return false;
    }
    if (config.allApps) {
      return true;
    }
    return config.appLabels.indexOf(appLabel) !== -1;
  }

  function safeLabelFragment(appLabel) {
    return String(appLabel).replace(/[^A-Za-z0-9_-]/g, "-");
  }

  function deriveAppLabel(groupElement) {
    var className = groupElement && typeof groupElement.className === "string"
      ? groupElement.className
      : "";
    var classes = className.split(/\s+/);
    for (var index = 0; index < classes.length; index += 1) {
      if (classes[index].indexOf("app-") === 0) {
        return classes[index].slice(4);
      }
    }
    return null;
  }

  function readCookieValue(doc, cookieName) {
    var cookieSource = doc && typeof doc.cookie === "string" ? doc.cookie : "";
    if (!cookieSource) {
      return null;
    }

    var parts = cookieSource.split(";");
    for (var index = 0; index < parts.length; index += 1) {
      var segment = parts[index].trim();
      if (segment.indexOf(cookieName + "=") === 0) {
        return segment.slice(cookieName.length + 1);
      }
    }

    return null;
  }

  function parseCollapsedAppLabels(doc, cookieName) {
    try {
      var rawValue = readCookieValue(doc, cookieName || COOKIE_NAME);
      if (!rawValue) {
        return [];
      }

      var seen = Object.create(null);
      var labels = [];
      var parts = rawValue.split(",");

      for (var index = 0; index < parts.length; index += 1) {
        var label = "";
        try {
          label = decodeURIComponent(parts[index]).trim();
        } catch (decodeError) {
          continue;
        }
        if (!/^[A-Za-z0-9_]+$/.test(label) || seen[label]) {
          continue;
        }
        seen[label] = true;
        labels.push(label);
      }

      return labels;
    } catch (error) {
      return [];
    }
  }

  function encodeCollapsedAppLabels(labels) {
    return labels.map(function (label) {
      return encodeURIComponent(label);
    }).join(",");
  }

  function buildCookieString(doc, labels, cookieName) {
    var cookie = (cookieName || COOKIE_NAME) + "=";
    if (labels.length > 0) {
      cookie += encodeCollapsedAppLabels(labels);
      cookie += "; Max-Age=" + COOKIE_MAX_AGE;
    } else {
      cookie += "; Max-Age=0";
    }

    cookie += "; Path=/; SameSite=Lax";
    if (doc && doc.location && doc.location.protocol === "https:") {
      cookie += "; Secure";
    }
    return cookie;
  }

  function writeCollapsedAppLabels(doc, labels, cookieName) {
    try {
      doc.cookie = buildCookieString(doc, labels, cookieName);
    } catch (error) {
      return false;
    }
    return true;
  }

  function getSidebar(doc) {
    if (!doc || typeof doc.getElementById !== "function") {
      return null;
    }
    return doc.getElementById(SIDEBAR_ID);
  }

  function getDashboardAppList(doc) {
    if (!doc || typeof doc.querySelector !== "function") {
      return null;
    }
    return doc.querySelector(DASHBOARD_APP_LIST_SELECTOR);
  }

  function getNavFilter(sidebar) {
    if (!sidebar || typeof sidebar.querySelector !== "function") {
      return null;
    }
    return sidebar.querySelector("#" + NAV_FILTER_ID);
  }

  function getAppGroupElements(sidebar) {
    if (!sidebar || typeof sidebar.querySelectorAll !== "function") {
      return [];
    }
    return Array.prototype.slice.call(sidebar.querySelectorAll("div[class*='app-']"));
  }

  function getModelContainer(groupElement) {
    var tableElement = groupElement && typeof groupElement.querySelector === "function"
      ? groupElement.querySelector("table")
      : null;
    if (!tableElement) {
      return null;
    }
    if (tableElement.tBodies && tableElement.tBodies.length > 0) {
      return tableElement.tBodies[0];
    }
    return typeof tableElement.querySelector === "function"
      ? tableElement.querySelector("tbody")
      : null;
  }

  function getGroupTitle(groupElement) {
    var captionLink = groupElement && typeof groupElement.querySelector === "function"
      ? groupElement.querySelector("caption a")
      : null;
    if (!captionLink || typeof captionLink.textContent !== "string") {
      return "app";
    }
    return captionLink.textContent.trim() || "app";
  }

  function ensureModelContainerId(modelContainer, appLabel) {
    if (!modelContainer.id) {
      modelContainer.id = "django-admin-collapse-apps-models-" + safeLabelFragment(appLabel);
    }
    if (typeof modelContainer.classList !== "undefined") {
      modelContainer.classList.add(MODELS_CLASS);
    }
    return modelContainer.id;
  }

  function updateToggleText(toggleButton, isCollapsed) {
    toggleButton.setAttribute("aria-expanded", isCollapsed ? "false" : "true");
  }

  function updateToggleLabel(toggleButton, appTitle, isCollapsed) {
    var action = isCollapsed ? "Expand" : "Collapse";
    toggleButton.setAttribute("aria-label", action + " " + appTitle + " app");
    toggleButton.title = action + " " + appTitle;
  }

  function renderGroupState(groupState, searchActive) {
    var effectiveCollapsed = Boolean(groupState.userCollapsed) && !searchActive;

    groupState.groupElement.classList.toggle(GROUP_COLLAPSED_CLASS, effectiveCollapsed);
    groupState.modelContainer.hidden = effectiveCollapsed;
    updateToggleText(groupState.toggleButton, effectiveCollapsed);
    updateToggleLabel(groupState.toggleButton, groupState.appTitle, effectiveCollapsed);
  }

  function collectCollapsedLabels(groupStates) {
    var labels = [];
    for (var index = 0; index < groupStates.length; index += 1) {
      if (groupStates[index].userCollapsed) {
        labels.push(groupStates[index].appLabel);
      }
    }
    return labels;
  }

  function syncCookie(doc, groupStates, cookieName) {
    return writeCollapsedAppLabels(doc, collectCollapsedLabels(groupStates), cookieName);
  }

  function setUserCollapsed(groupState, nextValue, sidebarState) {
    groupState.userCollapsed = Boolean(nextValue);
    renderGroupState(groupState, sidebarState.searchActive);
    syncCookie(sidebarState.documentRef, sidebarState.groupStates, sidebarState.cookieName);
  }

  function ensureToggleButton(doc, groupElement, modelContainer, appLabel, appTitle, sidebarState) {
    var captionElement = groupElement.querySelector("caption");
    if (!captionElement) {
      return null;
    }

    groupElement.classList.add(GROUP_CLASS);
    captionElement.classList.add(CAPTION_CLASS);
    groupElement.setAttribute(APP_LABEL_ATTR, appLabel);
    ensureModelContainerId(modelContainer, appLabel);

    var existingButton = captionElement.querySelector("." + TOGGLE_CLASS);
    if (existingButton) {
      return existingButton;
    }

    var toggleButton = doc.createElement("button");
    toggleButton.type = "button";
    toggleButton.className = TOGGLE_CLASS;
    toggleButton.setAttribute("aria-controls", modelContainer.id);
    toggleButton.dataset.djangoAdminCollapseAppsToggle = "true";
    updateToggleText(toggleButton, false);
    updateToggleLabel(toggleButton, appTitle, false);

    toggleButton.addEventListener("click", function () {
      setUserCollapsed(
        sidebarState.groupIndex[appLabel],
        !sidebarState.groupIndex[appLabel].userCollapsed,
        sidebarState
      );
    });

    captionElement.insertBefore(toggleButton, captionElement.firstChild);
    return toggleButton;
  }

  function applyStoredState(sidebarState) {
    var collapsedLabels = parseCollapsedAppLabels(sidebarState.documentRef, sidebarState.cookieName);
    var collapsedLookup = Object.create(null);

    for (var index = 0; index < collapsedLabels.length; index += 1) {
      collapsedLookup[collapsedLabels[index]] = true;
    }

    for (var stateIndex = 0; stateIndex < sidebarState.groupStates.length; stateIndex += 1) {
      var groupState = sidebarState.groupStates[stateIndex];
      groupState.userCollapsed = Boolean(collapsedLookup[groupState.appLabel]);
      renderGroupState(groupState, sidebarState.searchActive);
    }
  }

  function syncUserCollapsedFromCookie(sidebarState) {
    var collapsedLabels = parseCollapsedAppLabels(sidebarState.documentRef, sidebarState.cookieName);
    var collapsedLookup = Object.create(null);

    for (var index = 0; index < collapsedLabels.length; index += 1) {
      collapsedLookup[collapsedLabels[index]] = true;
    }

    for (var stateIndex = 0; stateIndex < sidebarState.groupStates.length; stateIndex += 1) {
      var groupState = sidebarState.groupStates[stateIndex];
      groupState.userCollapsed = Boolean(collapsedLookup[groupState.appLabel]);
    }
  }

  function setSearchActive(sidebarState, isActive) {
    sidebarState.searchActive = Boolean(isActive);
    sidebarState.sidebarElement.classList.toggle(SEARCH_ACTIVE_CLASS, sidebarState.searchActive);
    if (!sidebarState.searchActive) {
      syncUserCollapsedFromCookie(sidebarState);
    }

    for (var index = 0; index < sidebarState.groupStates.length; index += 1) {
      renderGroupState(sidebarState.groupStates[index], sidebarState.searchActive);
    }
  }

  function bindSearchBehavior(sidebarState) {
    var navFilter = getNavFilter(sidebarState.sidebarElement);
    if (!navFilter || typeof navFilter.addEventListener !== "function") {
      return;
    }

    navFilter.addEventListener("input", function () {
      setSearchActive(sidebarState, Boolean(navFilter.value && navFilter.value.trim()));
    });
  }

  function initializeAppList(doc, config, appListElement, bindSearch) {
    if (!appListElement || appListElement.getAttribute(INITIALIZED_ATTR) === "true") {
      return null;
    }

    var groupElements = getAppGroupElements(appListElement);
    if (groupElements.length === 0) {
      appListElement.setAttribute(INITIALIZED_ATTR, "true");
      return null;
    }

    var sidebarState = {
      documentRef: doc,
      sidebarElement: appListElement,
      searchActive: false,
      cookieName: (config && config.cookieName) || COOKIE_NAME,
      groupStates: [],
      groupIndex: Object.create(null),
    };

    for (var index = 0; index < groupElements.length; index += 1) {
      var groupElement = groupElements[index];
      var appLabel = deriveAppLabel(groupElement);
      if (!isEligibleApp(config, appLabel)) {
        continue;
      }

      var modelContainer = getModelContainer(groupElement);
      var captionElement = groupElement.querySelector("caption");
      if (!modelContainer || !captionElement) {
        continue;
      }

      var appTitle = getGroupTitle(groupElement);
      var toggleButton = ensureToggleButton(
        doc,
        groupElement,
        modelContainer,
        appLabel,
        appTitle,
        sidebarState
      );
      if (!toggleButton) {
        continue;
      }

      var groupState = {
        appLabel: appLabel,
        appTitle: appTitle,
        groupElement: groupElement,
        modelContainer: modelContainer,
        toggleButton: toggleButton,
        userCollapsed: false,
      };
      sidebarState.groupStates.push(groupState);
      sidebarState.groupIndex[appLabel] = groupState;
    }

    if (sidebarState.groupStates.length === 0) {
      appListElement.setAttribute(INITIALIZED_ATTR, "true");
      return null;
    }

    applyStoredState(sidebarState);
    if (bindSearch) {
      bindSearchBehavior(sidebarState);
    }
    appListElement.setAttribute(INITIALIZED_ATTR, "true");
    return sidebarState;
  }

  function initializeSidebar(doc, config) {
    return Boolean(initializeAppList(doc, config, getSidebar(doc), true));
  }

  function initializeDashboardAppList(doc, config) {
    return Boolean(initializeAppList(doc, config, getDashboardAppList(doc), false));
  }

  function start(docOverride) {
    try {
      var doc = docOverride || document;
      var appListStates = [];
      var sidebarState = initializeAppList(doc, globalState.config, getSidebar(doc), true);
      var dashboardState = initializeAppList(
        doc,
        globalState.config,
        getDashboardAppList(doc),
        false
      );
      if (sidebarState) {
        appListStates.push(sidebarState);
      }
      if (dashboardState) {
        appListStates.push(dashboardState);
      }
      globalState.appListStates = appListStates;
      globalState.sidebarState = sidebarState || null;
      globalState.dashboardState = dashboardState || null;
      return appListStates.length > 0;
    } catch (error) {
      return false;
    }
  }

  globalState.constants = {
    configElementId: CONFIG_ELEMENT_ID,
    cookieName: COOKIE_NAME,
    dashboardAppListSelector: DASHBOARD_APP_LIST_SELECTOR,
    sidebarId: SIDEBAR_ID,
  };
  globalState.config = parseRuntimeConfig();
  globalState.isEligibleApp = function (appLabel) {
    return isEligibleApp(globalState.config, appLabel);
  };
  globalState.init = start;
  globalState.__test = {
    buildCookieString: buildCookieString,
    collectCollapsedLabels: collectCollapsedLabels,
    deriveAppLabel: deriveAppLabel,
    encodeCollapsedAppLabels: encodeCollapsedAppLabels,
    initializeAppList: initializeAppList,
    initializeDashboardAppList: initializeDashboardAppList,
    initializeSidebar: initializeSidebar,
    parseCollapsedAppLabels: parseCollapsedAppLabels,
    renderGroupState: renderGroupState,
    resolveCookieName: resolveCookieName,
  };

  window[NAMESPACE] = globalState;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      start(document);
    });
  } else {
    start(document);
  }
})();

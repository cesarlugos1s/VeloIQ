/*
 * Collapsible side panels of the documentation site: the left menu and the right table of contents.
 *
 * Each side panel of the MkDocs Material theme gets one button. While the panel is expanded it is a small arrow at its top; while the panel is
 * collapsed it is the whole narrow column, with the arrow and the panel's name written vertically. The name is the one the theme gives the panel's
 * navigation in the site's language. The look, and the window widths where all this applies, are in collapse_side_panels.css.
 * Self-contained: no library and nothing loaded from the network.
 */
(function () {
  "use strict";

  var SIDE_PANELS = [
    { sidebarClass: "md-sidebar--primary", navigationClass: "md-nav--primary",
      collapsedClass: "site-left-menu-collapsed", storageKey: "veloiq-documentation-left-menu-collapsed" },
    { sidebarClass: "md-sidebar--secondary", navigationClass: "md-nav--secondary",
      collapsedClass: "site-table-of-contents-collapsed", storageKey: "veloiq-documentation-table-of-contents-collapsed" }
  ];

  // The browser may refuse storage (privacy settings, some pages opened from disk): the buttons then work on the current page only.
  function readStoredState(storageKey) {
    try { return window.localStorage.getItem(storageKey) === "true"; } catch (error) { return false; }
  }

  function storeState(storageKey, collapsed) {
    try { window.localStorage.setItem(storageKey, String(collapsed)); } catch (error) { /* keep the state of this page */ }
  }

  // spec: collapse-documentation-site-side-panels :: Collapse and expand each side panel
  // spec: collapse-documentation-site-side-panels :: Remember the state of each side panel
  // Add the collapse button to one side panel and apply its stored state. A panel with nothing to list gets no button.
  function addCollapseButton(sidePanel) {
    var sidebar = document.querySelector("." + sidePanel.sidebarClass);
    var navigation = sidebar && sidebar.querySelector("." + sidePanel.navigationClass);
    if (!navigation || !navigation.querySelector(".md-nav__list")) { return; }
    var panelName = navigation.getAttribute("aria-label") || "";

    var button = document.createElement("button");
    button.type = "button";
    button.className = "site-panel-button";
    button.title = panelName;
    button.setAttribute("aria-label", panelName);
    var nameLabel = document.createElement("span");
    nameLabel.className = "site-panel-name";
    nameLabel.textContent = panelName;
    button.appendChild(nameLabel);

    function showState(collapsed) {
      document.documentElement.classList.toggle(sidePanel.collapsedClass, collapsed);
      button.setAttribute("aria-expanded", String(!collapsed));
    }

    button.addEventListener("click", function () {
      var collapsed = !document.documentElement.classList.contains(sidePanel.collapsedClass);
      showState(collapsed);
      storeState(sidePanel.storageKey, collapsed);
    });
    sidebar.insertBefore(button, sidebar.firstChild);
    showState(readStoredState(sidePanel.storageKey));
  }

  // spec: read-specifications-on-documentation-site :: Reader controls the reading width
  SIDE_PANELS.forEach(addCollapseButton);
})();

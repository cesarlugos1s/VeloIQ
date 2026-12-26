"""VeloIQ extension manifest contract.

Extension packages declare themselves to the framework by:

1. Subclassing ``VeloIQExtension`` and filling in the class-level attributes.
2. Pointing to the subclass via a ``veloiq.extensions`` entry point in their
   ``pyproject.toml``::

       [project.entry-points."veloiq.extensions"]
       iqvigilant = "iqvigilant.manifest:ExtensionManifest"

The framework discovers all installed extensions at app startup by scanning
that entry point group.  The host app needs no changes — installing and
generating is enough.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Optional


class VeloIQExtension:
    """Base class / contract for VeloIQ extension manifests.

    Subclass this in your extension package and override the class attributes.
    All path fields (``static_dir``, ``frontend_pages_dir``) are relative to
    the installed Python package directory (i.e. the directory that contains
    your ``__init__.py``).

    Example::

        from veloiq_framework import VeloIQExtension

        class ExtensionManifest(VeloIQExtension):
            name = "iqvigilant"
            version = "1.0.0"
            modules_package = "iqvigilant.modules"
            static_dir = "static"
            frontend_pages_dir = "frontend/pages"
    """

    # ── Required ──────────────────────────────────────────────────────────────

    #: Short identifier used in URL paths and log messages (e.g. "iqvigilant").
    name: str = ""

    #: Dotted Python package path that contains the extension's modules
    #: (e.g. "iqvigilant.modules").  The loader will scan this package the
    #: same way it scans the host app's ``app/modules/``.
    modules_package: str = ""

    # ── Optional ──────────────────────────────────────────────────────────────

    #: Human-readable version string.
    version: str = "0.1.0"

    #: Path *relative to the installed package directory* where pre-built JS
    #: bundles for custom UX live (e.g. "static").  Mounted by the framework
    #: at ``/ext/{name}/``.  Leave ``None`` if the extension has no custom UI.
    static_dir: Optional[str] = None

    #: Path *relative to the installed package directory* where the
    #: extension's ``frontend/src/pages/`` schema files are stored as package
    #: data (e.g. "frontend/pages").  ``veloiq generate`` copies these into
    #: the host app's ``frontend/src/pages/`` directory.
    #: Leave ``None`` if the extension ships no schema files.
    frontend_pages_dir: Optional[str] = None

    #: Path *relative to the installed package directory* where the extension's
    #: React page components (``.tsx``) are stored as package data
    #: (e.g. "frontend/components").  ``veloiq generate`` copies these into the
    #: host app's ``frontend/src/pages/{name}/`` directory so the routes declared
    #: in :attr:`routes` can import them.  Leave ``None`` if the extension ships
    #: no page components.
    frontend_components_dir: Optional[str] = None

    #: Routes contributed to the host app's router.  Each entry is a dict::
    #:
    #:     {
    #:         "path": "/iqvigilant-license",     # URL path
    #:         "component": "LicenseManagement",  # import name used in the route
    #:         "source": "LicenseManagement.tsx", # file under frontend_components_dir
    #:         "export": "default",               # "default" or a named export
    #:     }
    #:
    #: ``veloiq generate`` turns these into ready-to-mount ``element`` entries in
    #: the generated ``extensions.gen.tsx``.
    routes: list = []

    #: Items added to the host app's user dropdown menu.  Each entry is a dict::
    #:
    #:     {
    #:         "key": "iqvigilant-license",       # unique key
    #:         "label": "IQVigilant Licensing",   # menu label
    #:         "icon": "KeyOutlined",             # Ant Design icon component name
    #:         "route": "/iqvigilant-license",    # path navigated to on click
    #:     }
    user_menu_items: list = []

    #: Per-resource Show-page overrides.  Each entry replaces the host app's
    #: default ``DynamicShow`` for one resource with a custom component::
    #:
    #:     {
    #:         "resource": "cw_nlchat",        # Refine resource name (= model.resource)
    #:         "component": "NLChatShow",      # import name used internally
    #:         "source": "NLChatShow.tsx",     # file under frontend_components_dir
    #:         "export": "NLChatShow",         # "default" or a named export
    #:     }
    #:
    #: ``veloiq generate`` emits these as an ``extensionShowComponents`` map in
    #: ``extensions.gen.tsx`` keyed by resource; the host App.tsx renders the
    #: mapped component at ``/{resource}/show/:id`` instead of ``DynamicShow``.
    show_overrides: list = []

    #: Per-resource Edit-page overrides (same format as :attr:`show_overrides`).
    edit_overrides: list = []

    #: Per-resource Create-page overrides (same format as :attr:`show_overrides`).
    create_overrides: list = []

    #: Per-resource List-page overrides (same format as :attr:`show_overrides`).
    list_overrides: list = []

    #: ``global_components`` — components the host App.tsx renders globally
    #: (outside the route hierarchy, e.g. sticky banners).  Each entry is a
    #: dict::
    #:
    #:     {
    #:         "component": "AlertBanner",      # import name
    #:         "source": "AlertBanner.tsx",     # file under frontend_components_dir
    #:         "export": "default",             # "default" or a named export
    #:         "export_name": "exceptionAlertBannerComponent",  # TS variable name
    #:         "help_text": "...",              # optional — markdown blurb shown in the
    #:                                          # Help drawer for pages using this button
    #:                                          # (only meaningful when this export_name
    #:                                          # is also listed in list_header_button_components
    #:                                          # or show_header_button_components below)
    #:     }
    global_components: list = []

    #: ``list_header_button_components`` — ``export_name`` strings (each must
    #: already be declared in this manifest's ``global_components``) to render
    #: as extra header buttons on the DEFAULT ``DynamicList`` page of EVERY
    #: resource in the host app (i.e. any resource not covered by a
    #: ``list_overrides`` entry or another extension's list override).
    #: ``veloiq generate`` collects these across all enabled extensions and
    #: emits a ``globalListHeaderButtonComponents`` array in
    #: ``extensions.gen.tsx``; the host App.tsx wires it into ``DynamicList``'s
    #: ``extraHeaderButtons`` prop automatically (no host code to write) — see
    #: the ``VELOIQ:GLOBAL_LIST_HEADER_BUTTONS`` marker block it maintains
    #: there. Each referenced component receives ``{ resource, model, allModels }``.
    list_header_button_components: list = []

    #: ``show_header_button_components`` — same idea as
    #: :attr:`list_header_button_components`, but for the DEFAULT ``DynamicShow``
    #: page of every resource, wired into ``DynamicShow``'s ``extraHeaderButtons``
    #: prop via the ``VELOIQ:GLOBAL_SHOW_HEADER_BUTTONS`` marker block. Each
    #: referenced component receives ``{ resource, model, record, allModels }``.
    show_header_button_components: list = []

    #: ``dashboard_tab_header_components`` — ``export_name`` strings (each must
    #: already be declared in this manifest's ``global_components``) to render
    #: once per Dashboard tab, in that tab's label area. Unlike
    #: :attr:`list_header_button_components`/:attr:`show_header_button_components`
    #: (every resource in the app), this targets the single, well-known
    #: Dashboard page, so it's wired by patching the host App.tsx's one literal
    #: ``<DashboardPage />`` tag rather than a per-resource marker. Each
    #: referenced component receives ``{ tab, allModels }``.
    dashboard_tab_header_components: list = []

    #: ``global_header_components`` — ``export_name`` strings (each must
    #: already be declared in this manifest's ``global_components``) to render
    #: as a persistent icon button in the app's global header, next to Global
    #: Search — visible on every page, not scoped to a resource. Wired into
    #: ``LayoutWrapper``'s ``globalHeaderComponents`` prop via the
    #: ``VELOIQ:GLOBAL_HEADER_COMPONENTS`` marker block in host ``App.tsx``.
    #: Each referenced component receives no props — it renders identically
    #: everywhere, so put per-page logic (routing, record creation) inside the
    #: component itself.
    global_header_components: list = []

    #: Path *relative to the installed package directory* of the extension's
    #: translation catalogs, laid out as ``<locale>/LC_MESSAGES/messages.po``.
    #: One catalog per locale holds BOTH the extension's backend ``_()``
    #: strings and its frontend UI ``_()`` strings. The framework layers it
    #: above VeloIQ's own catalog and below the host app's, so every host app
    #: gets the extension's translations and can still override any of them.
    #: Ignored when the directory doesn't exist.
    locales_dir: Optional[str] = "locales"

    #: Path *relative to the installed package directory* of the extension's
    #: packaged ``jm_config.ini`` defaults (e.g. ``"modules/nlp/jm_config.ini"``).
    #: ``jm_obtain_config()`` layers it above VeloIQ's own ``jm_config.ini`` and
    #: below the host app's, so the extension's settings have defaults in every
    #: host app and the host app can still override any of them.
    #: ``None`` (the default) or a missing file means no packaged config.
    config_file: Optional[str] = None

    #: Path *relative to the installed package directory* of the extension's
    #: packaged ``banners.json`` (collapsible model-based banners, see
    #: ``veloiq_framework.banners``). The framework merges it below the host
    #: app's ``config/banners.json``, so a host app can override or disable any
    #: of the extension's banners by key. ``None`` or a missing file means the
    #: extension ships no banners.
    banners_file: Optional[str] = None

    #: Request path prefixes (full paths, e.g. ``/api/my-extension/webhooks/``)
    #: that skip the framework's login-token check and role check, for
    #: endpoints that authenticate the caller themselves (a signed webhook, an
    #: API key). The extension's endpoint MUST check the caller; an empty tuple
    #: (the default) opens nothing.
    public_path_prefixes: tuple = ()

    #: Path *relative to the installed package directory* of the extension's
    #: packaged ``page_configs.json``: page configurations (sections and the
    #: row/column of each field) of the extension's own pages, in the format
    #: of the host app's ``config/page_configs.json``. The framework layers it
    #: above VeloIQ's own and below the host app's file (see
    #: ``veloiq_framework.merge_layered_page_configs``). ``None`` or a missing
    #: file means the extension ships no page configurations.
    page_configs_file: Optional[str] = None

    # Personalization Element Types this extension lists in the Personalization
    # Console (PersonalizationElementProvider instances).
    personalization_element_providers: list = []
    # The language model connection this extension offers to Describe what you want
    # (a PersonalizationLanguageModel instance), or None.
    personalization_language_model = None
    # Protections set in code on a model (CodeSetProtectionBadge instances),
    # shown read-only in the Personalization Console.
    code_set_protection_badges: list = []

    # ── Path resolution helpers ───────────────────────────────────────────────

    def package_dir(self) -> Path:
        """Return the absolute path to the installed Python package directory.

        Derived from the top-level package in ``modules_package``
        (e.g. "iqvigilant" from "iqvigilant.modules").
        """
        top_pkg = self.modules_package.split(".")[0] if self.modules_package else self.name
        spec = importlib.util.find_spec(top_pkg)
        if spec is None or spec.origin is None:
            raise RuntimeError(
                f"Cannot locate package '{top_pkg}' for extension '{self.name}'. "
                "Make sure the extension is properly installed."
            )
        return Path(spec.origin).parent

    def resolved_static_dir(self) -> Optional[Path]:
        """Return the absolute path to the static bundles directory, or None."""
        if not self.static_dir:
            return None
        p = self.package_dir() / self.static_dir
        return p if p.exists() else None

    def resolved_frontend_pages_dir(self) -> Optional[Path]:
        """Return the absolute path to the frontend pages directory, or None."""
        if not self.frontend_pages_dir:
            return None
        p = self.package_dir() / self.frontend_pages_dir
        return p if p.exists() else None

    def resolved_frontend_components_dir(self) -> Optional[Path]:
        """Return the absolute path to the frontend components directory, or None."""
        if not self.frontend_components_dir:
            return None
        p = self.package_dir() / self.frontend_components_dir
        return p if p.exists() else None

    def resolved_locales_dir(self) -> Optional[Path]:
        """Return the absolute path to the translation catalogs directory, or None."""
        if not self.locales_dir:
            return None
        p = self.package_dir() / self.locales_dir
        return p if p.exists() else None

    def resolved_config_file(self) -> Optional[Path]:
        """Return the absolute path to the packaged ``jm_config.ini``, or None."""
        if not self.config_file:
            return None
        p = self.package_dir() / self.config_file
        return p if p.is_file() else None

    def resolved_banners_file(self) -> Optional[Path]:
        """Return the absolute path to the packaged ``banners.json``, or None."""
        if not self.banners_file:
            return None
        p = self.package_dir() / self.banners_file
        return p if p.is_file() else None

    def resolved_page_configs_file(self) -> Optional[Path]:
        """Return the absolute path to the packaged ``page_configs.json``, or None."""
        if not self.page_configs_file:
            return None
        p = self.package_dir() / self.page_configs_file
        return p if p.is_file() else None

    # ── Validation ────────────────────────────────────────────────────────────

    def validate(self) -> None:
        """Raise ``ValueError`` if required fields are missing."""
        if not self.name:
            raise ValueError(f"{self.__class__.__name__}: 'name' is required.")
        if not self.modules_package:
            raise ValueError(
                f"Extension '{self.name}': 'modules_package' is required."
            )

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r} version={self.version!r}>"

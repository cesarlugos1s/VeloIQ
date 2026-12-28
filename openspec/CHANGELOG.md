# Changelog

## unreleased

- answer-personalization-questions-within-a-size-limit (2026-12-27): modified features/ask-questions-about-personalizations-in-the-personalization-console
- describe-veloiq-personalizations-for-questions (2026-12-27): added features/describe-veloiq-elements-for-questions; modified features/describe-a-personalization-in-the-personalization-console
- ask-about-personalizations-in-the-personalization-console (2026-12-27): added features/ask-questions-about-personalizations-in-the-personalization-console
- draw-the-personalization-map-from-top-to-bottom (2026-12-27): modified features/group-personalization-element-types-by-module-group
- color-code-the-personalization-map-by-module-group (2026-12-26): modified features/group-personalization-element-types-by-module-group
- keep-framework-tables-in-generated-migrations (2026-12-26): added capabilities/database-migrations, features/keep-framework-tables-in-generated-migrations
- keep-history-and-roll-back-in-the-personalization-console (2026-12-26): added entity-definitions/PersonalizationRevision, features/keep-history-and-roll-back-personalizations-in-the-personalization-console; modified capabilities/personalization-console
- move-personalizations-between-environments-in-the-personalization-console (2026-12-26): added features/move-personalizations-between-environments-in-the-personalization-console; modified capabilities/personalization-console
- describe-connection-and-access-personalizations-in-the-personalization-console (2026-12-26): modified features/describe-a-personalization-in-the-personalization-console
- describe-screen-personalizations-in-the-personalization-console (2026-12-26): modified features/describe-a-personalization-in-the-personalization-console
- show-the-personalization-map-in-the-explore-view (2026-12-26): modified features/group-personalization-element-types-by-module-group, features/map-personalizations-of-a-model-or-module
- group-personalization-element-types-by-module-group (2026-12-26): added features/group-personalization-element-types-by-module-group; modified features/explore-personalizations-by-model-module-and-application, features/map-personalizations-of-a-model-or-module
- describe-a-personalization-in-the-personalization-console (2026-12-26): added features/describe-a-personalization-in-the-personalization-console; modified capabilities/personalization-console
- show-each-module-once-and-in-the-language-of-the-screen (2026-12-26): modified features/explore-personalizations-by-model-module-and-application
- remove-the-element-panel-from-the-explore-view (2026-12-26): modified features/explore-personalizations-by-model-module-and-application
- collect-only-the-element-type-a-list-asks-for (2026-12-26): modified features/list-personalization-elements-by-access-and-licence
- fold-every-element-group-when-the-console-loads (2026-12-26): modified features/explore-personalizations-by-model-module-and-application
- show-element-types-as-cards-in-the-color-scheme (2026-12-26): modified features/explore-personalizations-by-model-module-and-application
- show-no-empty-state-above-the-lists-of-the-models (2026-12-26): modified features/explore-personalizations-by-model-module-and-application
- open-console-elements-in-a-new-tab (2026-12-26): modified features/explore-personalizations-by-model-module-and-application
- add-personalization-console (2026-12-25): added business-rules/only-administrators-add-personalizations, business-rules/personalization-elements-follow-read-access-and-licence, capabilities/personalization-console, features/add-personalizations-from-the-console, features/drill-down-and-act-on-crosstab-cells, features/explore-personalizations-by-model-module-and-application, features/list-personalization-elements-by-access-and-licence, features/map-personalizations-of-a-model-or-module, features/open-the-console-from-a-record-page, features/register-personalization-element-providers, features/register-veloiq-personalization-element-types, features/resize-collapsible-side-panels, features/show-personalization-coverage-in-a-crosstab
- list-all-values-of-categorical-columns-in-pages (2026-12-25): modified features/count-values-of-categorical-columns-in-analyze-statistics
- count-values-of-categorical-columns-with-many-values (2026-12-24): added capabilities/analyze-records-of-a-view, features/count-values-of-categorical-columns-in-analyze-statistics
- show-pending-elements-first-on-the-status-page (2026-12-22): modified features/list-unfinished-elements-apart
- list-unfinished-elements-apart-on-the-status-page (2026-12-22): added features/list-unfinished-elements-apart
- report-and-read-every-code-marker (2026-12-22): added capabilities/compute-implementation-status-from-code, features/read-a-code-marker-wherever-it-is-written, features/report-a-code-marker-that-cannot-be-read
- show-file-path-when-edit-button-is-clicked (2026-12-15): modified features/open-specification-in-editor-from-site-page
- open-wsl-fallback-link-in-windows (2026-12-15): modified features/configure-specification-editor-link
- edit-pending-change-files-from-site (2026-12-15): modified features/open-specification-in-editor-from-site-page
- edit-specifications-from-documentation-site (2026-12-15): added capabilities/edit-specifications-from-the-documentation-site, features/configure-specification-editor-link, features/open-documentation-site-after-build, features/open-specification-in-editor-from-site-page
- rename-change-priority-key-for-openspec (2026-12-15): modified features/record-priority-of-a-change
- prioritize-specification-changes (2026-12-15): added capabilities/prioritize-specification-changes, features/filter-kanban-board-by-priority, features/record-priority-of-a-change
- trace-specification-changes-from-proposal-to-release (2026-12-13): added capabilities/trace-specification-changes-by-release, features/document-where-each-change-is-tracked, features/ship-specification-workflow-with-new-applications, features/show-pending-changes-in-status-summary, features/stamp-applied-changes-as-unreleased

## v0.9.10

- keep-the-import-list-readable-while-and-after-reading (2026-12-10): modified features/import-from-a-listed-vendor-description
- offer-vendors-only-when-adding (2026-12-10): modified features/import-from-a-listed-vendor-description
- offer-vendor-published-api-descriptions (2026-12-10): added features/import-from-a-listed-vendor-description
- ship-api-candidates-with-the-shared-registry (2026-12-10): added features/add-operations-from-api-candidates
- complete-the-openapi-operation-import (2026-12-10): added non-functional-requirements/openapi-import-stays-within-bounded-memory; modified features/import-and-record-api-operations, features/test-an-operation-from-the-registry
- keep-element-history-when-requirements-are-removed (2026-12-10): added capabilities/keep-the-history-of-specification-elements, features/keep-history-when-requirements-are-removed
- specify-the-shared-connection-and-operation-registry (2026-12-10): added capabilities/shared-connection-and-operation-registry, entity-definitions/Connection, entity-definitions/ConnectionSecret, entity-definitions/DatabaseConnectionSettings, entity-definitions/FileConnectionSettings, entity-definitions/InboundApiEndpointSettings, entity-definitions/Operation, entity-definitions/RestConnectionSettings, entity-definitions/UsageSelection, entity-definitions/WebhookEndpointSettings, features/authenticate-a-rest-connection, features/discover-an-operation-from-a-url, features/import-and-record-api-operations, features/import-api-operations-through-a-guided-wizard, features/manage-connections-with-secrets-and-a-connection-test, features/select-shared-items-per-usage, features/test-an-operation-from-the-registry
- share-framework-entity-definitions-with-other-specifications (2026-12-10): added capabilities/build-specifications-on-framework-data, features/point-to-framework-entity-definitions
- show-which-change-introduced-each-requirement (2026-12-05): added features/show-the-change-of-each-requirement-on-element-pages
- group-specifications-into-modules (2026-12-05): added capabilities/organize-specifications-into-modules, features/browse-documentation-site-by-module, features/record-modules-as-openspec-areas
- show-documentation-site-without-font-downloads (2026-12-05): added features/use-no-downloaded-fonts-on-documentation-site
- count-pending-elements-on-documentation-home-page (2026-12-05): added features/count-pending-elements-on-home-page
- format-documentation-site-pending-notice (2026-12-05): added features/format-pending-change-notice
- show-pending-elements-on-documentation-site (2026-12-05): added features/show-elements-of-pending-changes
- bundle-documentation-site-diagram-library (2026-12-05): added features/show-documentation-site-diagrams-offline
- add-documentation-site-page-navigation-controls (2026-12-05): added features/navigate-documentation-site-pages; modified capabilities/read-specifications-on-documentation-site
- add-dark-mode-to-documentation-site (2026-12-05): added features/switch-documentation-site-colour-mode; modified capabilities/read-specifications-on-documentation-site
- fold-secondary-documentation-site-properties (2026-12-05): added features/fold-secondary-element-properties; modified capabilities/read-specifications-on-documentation-site
- search-documentation-site-opened-from-disk (2026-12-05): added features/search-documentation-site-from-disk; modified capabilities/read-specifications-on-documentation-site
- show-documentation-site-titles-above-properties (2026-12-05): added features/show-element-title-above-properties-table; modified capabilities/read-specifications-on-documentation-site
- keep-documentation-site-page-name-visible (2026-12-05): added features/keep-element-name-visible-while-reading; modified capabilities/read-specifications-on-documentation-site
- collapse-documentation-site-panels (2026-12-05): added capabilities/read-specifications-on-documentation-site, features/collapse-documentation-site-side-panels
- accept-names-that-already-exist-in-code (2026-12-05): added capabilities/specify-software-with-data-it-already-has, features/accept-declared-existing-names-in-entity-definitions

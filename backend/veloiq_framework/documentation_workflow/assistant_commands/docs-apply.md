Apply the approved documentation change: $ARGUMENTS

1. Run `veloiq docs change apply <change-name>`. Add `--product-version <version>` only when the author names the Product Version; otherwise the change is recorded as `unreleased`.
2. Run `veloiq docs spec generate-data-model` and `veloiq docs spec index-code`, then `veloiq docs spec check`.
3. Run `veloiq docs help sync <change-name>`, then complete each draft it creates in openspec/help-drafts/ using the feature scenarios.

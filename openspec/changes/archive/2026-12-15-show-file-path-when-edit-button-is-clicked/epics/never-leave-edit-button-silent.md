---
name: never-leave-edit-button-silent
type: epic
change: show-file-path-when-edit-button-is-clicked
created: '2026-12-15'
---
## Goal

An Edit button that cannot open an editor still tells the developer where the file is.

## Business value

A missing editor or link scheme costs a copied path, not a search through the repository.

## User stories

- developer-sees-file-path-when-editor-does-not-open

## Out of scope

- Detecting that an editor did not open: browsers do not report it.

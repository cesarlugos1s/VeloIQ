---
name: open-documentation-site-after-build
type: features
capability: edit-specifications-from-the-documentation-site
stories:
- developer-opens-site-after-build
data-not-applicable: opens a built file; no stored data
---
## Purpose

Show the documentation site as soon as it is built, from every way of building it.

## ADDED Requirements

### Requirement: Open the site after a successful build
`veloiq docs site build` SHALL open the home page of the built site in the default browser when the build succeeds, using the same way of opening as `veloiq docs board`, and SHALL end when the browser has been started.

#### Scenario: Successful build
- **WHEN** a developer runs `veloiq docs site build` and MkDocs builds the site
- **THEN** the home page of the site opens in the browser

### Requirement: Do not open a site that was not built
The command SHALL NOT open anything when MkDocs is not available or the build fails.

#### Scenario: MkDocs not installed
- **WHEN** the build cannot run
- **THEN** the message that says how to install MkDocs Material is shown and no browser opens

### Requirement: Opt out
`--no-open` SHALL build the site without opening it.

#### Scenario: Build in a pipeline
- **WHEN** a pipeline runs `veloiq docs site build --no-open`
- **THEN** no browser is started

### Requirement: Same behavior in the project explorer and Studio
The project explorer (TUI) and VeloIQ Studio SHALL run the same command, so the site opens from them too, and the Studio action SHALL not stay on "Running..." after the command ends.

#### Scenario: Studio
- **WHEN** a developer starts the site build in Studio
- **THEN** the site opens and the action shows that it finished

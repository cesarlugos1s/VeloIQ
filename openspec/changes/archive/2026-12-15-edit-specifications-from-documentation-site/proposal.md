## Why

A developer reading the documentation site cannot get from a specification page to the file that holds it, and must open the site by hand after every build. Finding and editing a requirement should take one click from the page where it is read, and building the site should show it, as `veloiq docs board` shows the kanban board.

## What Changes

- `veloiq docs site build` opens the built site's home page in the browser when it finishes, unless `--no-open` is given. The project explorer (TUI) and VeloIQ Studio run the same command, so they open it too.
- Each element page of the site has an Edit button. For an element of a pending change it opens the element's `spec.md` in the developer's code editor, at the line of the first requirement. For an applied element, which changes only through a change, it copies the commands that start a change that modifies the element.
- The editor is chosen with the `editor_link_template` setting of the `[documentation]` table of `veloiq.toml`; the default is the first known editor found installed on the machine, or the file itself when there is none.

## Capabilities

### New Capabilities

- `capabilities/edit-specifications-from-the-documentation-site`: A developer reaches and edits the source of a specification from its page of the documentation site, and the site opens after it is built.
- `features/open-documentation-site-after-build`: Open the built site in the browser, from the command line, the project explorer and VeloIQ Studio.
- `features/open-specification-in-editor-from-site-page`: Edit button on each element page.
- `features/configure-specification-editor-link`: Choose the code editor the Edit button opens.

### Modified Capabilities

- none

## Impact

The documentation workflow of `veloiq_framework` (`veloiq docs site build`, the site builder and the documentation settings), its tests, `docs/documentation-workflow.md` and `docs/cli-tools.md`.

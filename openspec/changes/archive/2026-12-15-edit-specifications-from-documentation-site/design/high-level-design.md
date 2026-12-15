## Overview

The site is static HTML opened from disk, so the Edit button cannot write files itself. It is a link that a code editor handles through its URL scheme, plus a copy-commands action for applied elements. No server is added.

## Components and interfaces

- `documentation_settings.py`: reads `editor_link_template` from `[documentation]`; `workflow_constants.py` holds the setting name and the default templates.
- `build_documentation_site.py`: while staging, records the working-folder path and first requirement line of each pending element page, and writes the Edit button into the page. It is skipped for sites built at a git tag.
- A small script in the site assets copies the commands of an applied element to the clipboard and shows the note, without internet access.
- `cli/docs.py` `site build`: new `--open/--no-open`; opens the home page with the shared browser opener of `build_specification_kanban_board.py`, which moves to a module with an explicit name for opening files in the browser so that both commands use it.
- The project explorer and Studio already run `veloiq docs site build`; they need no change beyond the opener not holding their output pipe, which the shared opener already guarantees.

## Decisions

- Editing a file needs a code editor on the developer's machine. VS Code is not part of Ubuntu or Linux Mint, so the build detects which known editors are installed (command names looked up on the path, in a fixed order, from a framework data file that `veloiq.toml` can extend), the `editor_link_template` setting overrides detection, and with no editor the button links to the file itself.
- Applied specifications are not opened for editing: the specification workflow requires a change. The button gives the commands instead.

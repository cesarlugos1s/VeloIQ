## Overview

Module is OpenSpec's area. The documentation workflow learns one optional folder level for every authored element type except features, reads `affected_areas` of changes, and builds a module-first menu.

## Components and interfaces

- One shared function that finds elements as `specs/<element type>/[<module>/]<name>`, used by scaffold, validate, apply, release stamping, code indexing, help drafts and the site builder, instead of each listing folders.
- `veloiq docs element new <type> <name> --module <module>` (not for features), `veloiq docs change new <name> --module <module>` (repeatable), `veloiq docs element move <name> --module <module>`.
- The documentation workflow guide, its assistant commands and `docs/documentation-workflow.md`.
- Site builder: module menu, module in properties and name bar, home counts and status table column.
- Tests with and without modules, including an apply with area folders.

## Decisions

- OpenSpec 2.2.0 finds specs in area folders and ignores no part of them: tested by validating and archiving a capability in an area, with and without underscores.
- Other element types do not inherit from changes: a trial on the Integration Hub listed 19 of 24 of them under six modules.
- Change folders cannot be grouped in OpenSpec, so `affected_areas` is used for changes.
- The generated data model keeps its `module` front matter, which already comes from the code.
- A change of several modules is listed once, not under each: repeating its pages in every module made the menu hard to read. An owner module was rejected as a choice someone would have to make, with no OpenSpec field for it.

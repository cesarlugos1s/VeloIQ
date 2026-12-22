---
page_keys: []
source-element: features/read-a-code-marker-wherever-it-is-written
status: draft
screenshots: []
---
# Read a code marker wherever it is written

Read a code marker where the developer naturally writes it, not only directly above a function, class or component.

## A code marker above a definition

The system SHALL attach a code marker to the definition that follows it, skipping blank lines, other comments and decorators of any number of lines, with no limit on the number of lines between the code marker and the definition. In TypeScript an `interface`, a `type` and an `enum` are definitions.

**Long decorator**

- **WHEN** a code marker is above a route decorator written over three lines
- **THEN** it is attached to the route function

**Many stacked code markers**

- **WHEN** ten code markers are stacked above one function
- **THEN** all ten are attached to that function

**TypeScript interface**

- **WHEN** a code marker is above an `interface`
- **THEN** it is attached to that `interface`

## A code marker inside a definition

The system SHALL attach a code marker that is written inside the body of a definition, and is not above another definition, to the innermost definition that contains it.

**Field of a model**

- **WHEN** a code marker is above a field of a model class
- **THEN** it is attached to the model class

**Statement in a function**

- **WHEN** a code marker is above a statement in a function body
- **THEN** it is attached to that function

**Statement in a component**

- **WHEN** a code marker is above a statement in a TypeScript component
- **THEN** it is attached to that component

## A code marker above a module-level assignment

The system SHALL attach a code marker that is outside any definition and above an assignment to the assigned name.

**Module constant**

- **WHEN** a code marker is above a constant of a Python module
- **THEN** the code reference names the module file and the constant

## Actions

<!-- One action button per line: `- <action_key>: <button label>`. Valid keys: create_new, export_csv, open_import, open_metadata, open_view_config, switch_view_type:gallery, switch_view_type:calendar, switch_view_type:kanban, switch_view_type:map, go_to_list, go_to_show, go_to_edit, pin_to_dashboard, open_explore -->

## Screenshots

<!-- List each screenshot as {file, route, caption} under `screenshots` in the front matter, then run `veloiq docs help screenshots`; the images appear here. -->

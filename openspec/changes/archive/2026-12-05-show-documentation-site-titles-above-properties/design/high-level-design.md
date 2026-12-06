## Overview

When it stages an element page, the site builder takes the title heading off the start of the specification text and writes it before the properties table.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: one function splits the leading `#` heading from the specification text; the element page is the name bar, the title, the properties table and the rest of the text.
- `backend/tests/test_documentation_workflow.py` and `CHANGELOG.md`.

## Decisions

- Only the generated pages change, so the specification files keep the form OpenSpec expects.
- Only a heading at the very start of the text is a title; later headings such as the data section stay where they are.

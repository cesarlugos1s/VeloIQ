## Overview

The link keeps working as it does. The script that already copies commands for applied elements also reacts to the link: it copies the path in `data-path` and shows the note.

## Components and interfaces

- `build_documentation_site.py`: adds `data-path` (Linux path) and, under WSL, `data-windows-path` to the Edit link, and a hidden note after it.
- `edit_specification_button.js` and `.css`: on click of the link, copy the path and show the note; the link itself is not cancelled.

## Decisions

- The browser cannot tell whether an editor opened, so the note is always shown.

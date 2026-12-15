## Overview

A fallback template that uses the WSL distribution name, chosen when the build runs under WSL and finds no editor.

## Components and interfaces

- `choose_specification_editor_link.py`: a second fallback template, `file://wsl.localhost{wsl_distribution}`-style, used under WSL; the choice carries a message.
- `build_documentation_site.py`: prints the message of the choice instead of the fixed one.

## Decisions

- A Windows editor is registered on Windows, not on the Linux PATH, so under WSL the setting is the reliable way to choose it; the message says so.

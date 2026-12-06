## Overview

The documentation commands run an OpenSpec tool that is installed with the framework, and never download it.

## Components and interfaces

- A script in `dev_tools/` bundles `@fission-ai/openspec` 2.2.0 and its dependencies into `documentation_workflow/openspec_tool/` (run by a developer, with internet, when the pinned version changes); the result is package data with the licences.
- `documentation_workflow/run_openspec_command.py`: run `node <bundled entry>` instead of `npx`.
- Declare the site generator as the optional dependency `veloiq-framework[docs]` (mkdocs-material), installed together with the framework rather than later.
- Tests, `docs/documentation-workflow.md`, `CHANGELOG.md`, and a run with an empty npm cache and the network cut.

## Decisions

- Ship the tool instead of relying on the npm cache, which can be empty or cleared.
- The size added to the package is measured and reported when implementing; the downloaded folder is 19 MB before bundling.

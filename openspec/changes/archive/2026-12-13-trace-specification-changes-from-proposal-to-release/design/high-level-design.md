## Overview

Make the Product Version of a specification change, and its pending or applied state, unambiguous in the tool, in the written workflow and on the documentation site.

## Components and interfaces

- `cli/docs.py`: `_resolve_product_version` returns the given Product Version or `unreleased`; it no longer reads `git describe`. The option help of `--product-version` says so.
- `documentation_workflow_guide.py` and `assistant_commands/docs-apply.md`: the same wording, and `/docs-apply` runs `change apply` with `--product-version` only when the author names a Product Version.
- `docs/common-specification-workflow.md`: a "Product Version of a change" section and a "Where a change is tracked" section; `docs/documentation-workflow.md` is aligned.
- `scaffold/docs/`: `veloiq new` copies the common specification workflow next to `application-development-standards.md`, and the host application's `CLAUDE.md` scaffold links it.
- `documentation_workflow/build_documentation_site.py` and `documentation_site_tables.py`: the summary of `render_status_view` gets a "Pending" count that is already computed for its table, and `_pending_status_rows` takes the epics of a capability or entity definition from the stories of its change.

## Decisions

- `unreleased` is the only default. A Product Version is typed only when the author is applying a change that ships in a version that already exists. The Product Version of the code stays computed from the git tags by `veloiq docs spec index-code`.
- A Pending Change keeps no implementation status, because the status is written into applied elements; it is counted separately instead.
- The workflow text is shipped, not linked, because a host application must work without internet access and without a local checkout of the framework.

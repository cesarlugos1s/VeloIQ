# Common specification-first workflow (OpenSpec, `veloiq docs`)

These rules apply to every repository specified with `veloiq docs`: the VeloIQ framework and the extension packages. Each
repository's `docs/specification-workflow.md` requires them and adds only what is specific to it. Where that file says something
different, it wins.

Follow this before creating or changing any specification, and before changing code. The tool itself is documented in
`docs/documentation-workflow.md` of the VeloIQ framework repository: read it first.

In this document, "the index script" is the `index_spec_code_markers.sh` script whose path the repository's own file gives.

## Source of the functional scope

The functional scope comes from a functional requirements specification document, or a proposal that contains it. If no source
document was given for a piece of work, ask for it. Do not invent requirements.

Write the specification and keep it in sync with the code. It is the main source of truth, so it must be complete, detailed and clear:

- Capabilities and features contain **all** the specifications of the source document.
- Epics and user stories contain **all** the specifications of those capabilities and features.
- As a guideline, one epic per capability and one user story per feature.
- Each user story links to its technical design documents (front matter key `design`).

## Tools

- Use only the `veloiq docs` commands (with `-C .`) and the `/docs-propose`, `/docs-implement` and `/docs-apply` commands.
  The one exception is the index script, which runs `veloiq docs spec index-code` for the repository's package layout.
- Create every file with the scaffold commands, then fill in its text. Never create files or folders under `openspec/` by hand.

## What is specified

Capabilities, features, business rules (including derivations, inferences and constraints), algorithms, non-functional
requirements and entity definitions, with their epics, user stories and technical designs.

The framework and the extension packages are not host applications, so the items that belong to a host application are **not**
specified: user journeys and the "User Journeys as Dashboard Content" story, the demo video and its story, the dashboard, search,
view type and page configuration elements, the website, implementation elements, the Personalization business rules JSON file, and
the list of models shared with other applications.

## Names in the text

Write the full name of each thing every time, never a shortened one: a shortened name makes the specification ambiguous.

- For example, write "Exception Definition", not "definition"; "Exception Alert", not "alert"; "NL Sentence", not "sentence".
- Be specific for clarity: name the kind of thing in full, not a generic word such as "type", "item" or "record". For example,
  write "One delimit action for each Entity Type", not "One delimit for each type". This applies to diagram labels as well.
- This applies to everything a reader sees: proposals, epics, stories, requirements, scenarios, diagrams, technical designs and
  tasks. Where kinds of the same thing differ, keep the full name with the kind: "query-based Exception Definition".
- Names that come from the code or are fixed text stay as they are: identifiers, relation names, element names and quoted examples.

## Diagrams

When a requirement is complex enough that a picture helps the reader understand it, add a Mermaid diagram next to it.
Typical cases:

- Data flow between components or systems, or a multi-step process with branches: `flowchart`.
- States of an object and the transitions between them: `stateDiagram-v2`.
- An exchange of messages between users, components or external services: `sequenceDiagram`.
- Several related entities: `erDiagram`.

Do not add diagrams to simple requirements. A diagram illustrates the text and does not replace it: every rule it shows is also
written in the requirement. Update it whenever the requirement changes. This applies to capabilities, features, other elements and
technical designs.

## Data model

- The documentation site draws, on the page of each entity, an "Entity relationship diagram": a Mermaid `erDiagram` laid out left to
  right (`direction LR`, so it does not grow wide) with the entity and each relation of its Relations table, labeled with the
  relation name. It is generated from the definition: do not write it in `definition.md`. Entities in the Relations table link to
  their pages from the table.
- All names of models, fields and relations in the specification are in English.
- An entity of the VeloIQ framework is never defined again in an extension package: point to it (see "Pointing to the VeloIQ
  framework's data" in `documentation-workflow.md`). In the framework, after an entity definition changes, run
  `dev_tools/copy_entity_definitions_into_framework_package.py`.
- Every model of the repository has an entity definition, with its fields and relations, following the naming conventions of the
  documentation workflow. Existing models are described with the names they have in the code.
- Every feature has `Data:` and `Relation:` lines pointing to entity definitions, or a `--data-not-applicable` reason.
- When a change adds a model, look at the existing vertical host applications first. For the same real-world
  entity, use the same industry-standard ontology, model, field, relation and database names, translation terms and business rule
  implementations.
- `openspec/specs/data-model/` stays empty: the entity definitions describe the data.

## Order of work

1. **Propose a change before any code.** Every modification (new model, field, relation, rule, behavior) gets its own change.
   - `veloiq docs change new <change-name>`
   - `veloiq docs epic new <epic-name> --change <change>`
   - `veloiq docs story new <story-name> --epic <epic> --change <change>`
   - `veloiq docs element new <type> <name> --change <change> ...` for each element.
     Add `--module` where the product has modules (see "Modules" in `documentation-workflow.md`).
   - Write each file in English: purpose, requirements and scenarios.
2. **Validate:** `veloiq docs change validate <change-name>`. Fix every error.
3. **Get approval.** Show a summary of the epics, stories and elements and stop. Do not run `veloiq docs change apply` or start
   building until the user approves.
4. **Implement**, following the specification and the "Development rules" of `CLAUDE.md`. Above each function or component that implements a requirement, add
   `# spec: <element-name> :: <Requirement name>` (`// spec:` in TypeScript).
5. **Apply and verify:**
   - `veloiq docs change apply <change-name>`, **without** `--product-version`: the change is recorded as `unreleased`. See
     "Product Version of a change" and "Where a change is tracked".
   - Run the index script. The implementation status must match what was built.
   - A requirement implemented in another repository is listed in
     `openspec/implementation-status-overrides.yaml`. A person's statement of status goes there, never into an element's front matter.
6. **Help documents:** `veloiq docs help sync <change-name>`, and `veloiq docs help screenshots` while a host app is running.
   Never set `status: reviewed`: a person reviews each draft. Run `veloiq docs help import` only for reviewed drafts.
7. **Documentation site:** `veloiq docs site build -C .`.

`veloiq docs spec generate-data-model` and `veloiq docs spec check` are **not** run here. Both need `backend/app/modules` and fail on
the framework and the extension packages.

## Product Version of a change

- A new change is always recorded under `unreleased`: the front matter of its elements and its entry in `openspec/CHANGELOG.md`.
  Never pass `--product-version` with the latest git tag: that Product Version is already released, so the change would be
  traced to a release that cannot contain it.
- Name a Product Version only when the author asks for one, for a change that ships in that version.
- There is one `unreleased` version at a time, and one `openspec/` folder for the repository. Never create a second folder, a
  folder named after a version, or a change under a version.
- The Product Version in which a requirement was built is not typed: `index-code` computes it from the git tags.

## Where a change is tracked

| Stage | Where | What shows it |
| --- | --- | --- |
| Proposed, not applied (Pending Change) | `openspec/changes/<change-name>/` | Listed as pending on the documentation site: under its change, under its element type, and in the *Pending, not applied* table and count of *implementation-status-by-epic*. It has **no implementation status**: the status is written only into applied elements. |
| Applied | `openspec/specs/`, and the archive in `openspec/changes/archive/` | Status `planned`, `partial` or `implemented`, in the element's front matter, the reverse views in `openspec/reverse-views/`, and the changelog under `unreleased`. |
| Built | `# spec:` markers in the code | The index script writes `implemented-by` and the status. A requirement implemented in another repository is listed in `openspec/implementation-status-overrides.yaml`. |
| Released | A git tag | `implemented-in-version` becomes the oldest tag that contains the marker. |

After each stage, run the index script and `veloiq docs site build -C .`, so that the status views and the site match. The
`reverse-views/` files and the site are generated: never edit them.

## Rules for later changes

- Any request to modify the repository starts with a new change and the same steps. Do not edit the code first.
- If code and specification disagree, say so, propose a change that fixes the specification, and wait for approval. Do not silently
  edit either one to hide the difference.
- Do not delete or rewrite applied specifications under `openspec/specs/`. Change them only through a change (MODIFIED or REMOVED
  requirements).
- Names of epics, stories and elements are descriptive kebab-case, in English, never numbered.
- Do not commit until the user has tested and confirmed.
- Stop any server started for screenshots or a site preview before finishing.

## Acceptance criteria

- `veloiq docs change validate` passes.
- The index script has run and the statuses match what was built.
- Every model, business rule and capability in the scope of the change has a specification element.
- `openspec/CHANGELOG.md` records the change.

## Environment hints

- Host applications built on VeloIQ persist their logs to `backend/logs/` by default. The `[logging]` section of `jm_config.ini`
  (`log_to_file`, `log_dir`) switches this on or off and changes the log location within the backend directory.
- A Plotly chart rendered in the backend that the frontend does not show is usually caused by the script that declares the Plotly
  JavaScript library missing before the chart. Add that declaration before the chart is rendered, for example in an index page.

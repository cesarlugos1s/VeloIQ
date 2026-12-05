# Common development rules for the VeloIQ framework and its extension packages

These rules apply to the VeloIQ framework, to the extension packages (IQVigilant, Advanced Development, Enterprise, Cognitive
Augmentation, Integration Hub) and to any work in a host application that touches them. They add to the
[application development standards](../backend/veloiq_framework/scaffold/docs/application-development-standards.md).

## Approvals and commits

- **Do not change the VeloIQ framework or an extension package on your own initiative.** When you think a change is needed, tell
  the requester and wait for approval.
- **Do not commit or push** to the VeloIQ framework or an extension package until the requester says so.

## Shared code

- Shared code lives in the VeloIQ framework. UI helpers that more than one extension needs go in the ui package
  (`packages/ui/src/components/PageStyling`) and are exported from its index.
- Extensions import them from `@juicemantics/veloiq-ui` and do not copy them.
- Extensions never depend on each other.

## Rebuilding after a framework UI change

Rebuild `packages/ui`, then rebuild the host app (`veloiq build`). Run `veloiq generate` in the host application being changed and
in the ones used for acceptance testing, so they also pick up new resources.

## View types

Before adding or changing a view type, read and follow
[`view-type-development-standard.md`](view-type-development-standard.md).

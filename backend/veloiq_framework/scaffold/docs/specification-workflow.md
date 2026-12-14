# Specification-first workflow of {{app_title}} (OpenSpec, `veloiq docs`)

**Read and follow [`common-specification-workflow.md`](common-specification-workflow.md), in this folder, first.** It is mandatory and
holds the rules for creating or changing specifications and code, including the Product Version a change is recorded under
(`unreleased`) and where each change is tracked. This file adds only what is specific to this application.

## This application

- The tool is documented by `veloiq docs --help`, and in `docs/documentation-workflow.md` of the VeloIQ framework repository
  (https://github.com/cesarlugos1s/VeloIQ/blob/main/docs/documentation-workflow.md).
- This application is a host application, so its specification also covers what the common workflow leaves out for the
  framework and the extension packages: user journeys, dashboard, search, view type and page configuration elements.
- Index script: there is none; run `veloiq docs spec index-code`, then `veloiq docs spec check`, then `veloiq docs site build -C .`.
- Spec markers go above the function or component that implements a requirement: `# spec: <element-name> :: <Requirement name>`
  in Python and `// spec:` in TypeScript.

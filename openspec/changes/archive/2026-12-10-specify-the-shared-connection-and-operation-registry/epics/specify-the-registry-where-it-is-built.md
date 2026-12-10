---
name: specify-the-registry-where-it-is-built
type: epic
change: specify-the-shared-connection-and-operation-registry
created: '2026-12-10'
---
## Goal

Specify the shared connection and operation registry in the VeloIQ framework, where its code is.

## Business value

The specification and the code of the registry change together, and every product that uses it reads one description.

## User stories

- developer-reads-the-registry-specification-in-the-framework

## Out of scope

- Any change of behaviour. The requirement text is the Integration Hub's, except the one new requirement about deleting a used item.
- Requirements about the behaviour of an extension package, such as flows, files, the migration of IQVigilant's API tools or the numbering of Advanced Development's items.

---
name: developer-registers-the-elements-of-an-extension
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/personalization-element-provider-registry
---
## User story

As an extension developer, I want to declare my Personalization Element Types in my extension manifest, so that the Personalization Console lists them with no change to VeloIQ.

## Acceptance criteria

- Given an installed extension with a provider, when the Personalization Console opens, then its types are listed.
- Given a provider that fails, when the console opens, then the other types are still listed.

## Specification elements this story changes

- features/register-personalization-element-providers
- capabilities/personalization-console

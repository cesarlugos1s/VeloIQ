# Personalization Console

One page (`/personalization-console`) that lists what has been personalized without code for a model, a module or the whole
application, opens each item, and starts new ones. Administrators can add; other users see what they may read.

## Views

- **Explore:** models and modules on the left, one card per element type beside it. Cards start folded. Open, Edit and a row
  click use a new tab.
- **Coverage:** a crosstab of models by element type.
- **Map:** a chart with the chosen model or module in the centre.

## Listing your own elements (extension packages)

Declare `personalization_element_providers` on your `VeloIQExtension`, with objects from
`veloiq_framework.personalization_console`:

- `PersonalizationElementProvider`: the type's key, label (msgid), lane, listing function, and optionally a creation address,
  licensed module and `administrators_only`.
- `PersonalizationElement`: one item, with its models (table names), modules, status and addresses.

A listing function is called on every load of the console and of each open list, so it must **only read stored data**: no
discovery, scanning or writing.

`code_set_protection_badges` declares protections that are set in code, shown as badges on a model.

## Language

Server texts follow the language of the screen: the app's `index.html` sets `window.__appLocale` to the language it loaded.
Apps created before this was added need that one line to match when their default language differs from the browser's.

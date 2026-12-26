## Design

- `PersonalizationElementProvider` gets `module_group`, a msgid; VeloIQ's providers declare Data and Access or Pages and Navigation.
- The scope and map endpoints return it with each group; the map places each node by its lane and groups each side by module group.
- Group names are translated with `_()` by the package that declares them.

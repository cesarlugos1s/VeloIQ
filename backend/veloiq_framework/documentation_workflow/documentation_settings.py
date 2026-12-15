"""Settings of the documentation workflow, read from the `[documentation]` table of the project's veloiq.toml."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from veloiq_framework.documentation_workflow.workflow_constants import (
    COLOR_MODE_SWITCH_NAME_SETTING, EDITOR_LINK_TEMPLATE_SETTING, EXISTING_NAMES_SETTING, EXTRA_EDITORS_SETTING,
    REQUIRE_FEATURE_DATA_SETTING,
)

PROJECT_SETTINGS_FILE_NAME = "veloiq.toml"
DOCUMENTATION_TABLE_NAME = "documentation"


@dataclass(frozen=True)
class DocumentationSettings:
    #: When true (the default), every feature carries its data (`data.md`) or says why it has none.
    require_feature_data: bool = True
    #: `Entity.name` entries for relations and fields that keep the names they have in the code.
    existing_names: tuple[str, ...] = ()
    #: Name of the documentation site's light and dark switch (tooltip and screen readers); empty shows the icon only.
    color_mode_switch_name: str = ""
    #: Link that opens a specification file in a code editor ({path}, {line}, {wsl_distribution}); empty means detect an installed editor.
    editor_link_template: str = ""
    #: Extra known editors the application adds to the framework's list: tables with name, commands and link_template.
    extra_editors: tuple[dict, ...] = ()


# spec: accept-declared-existing-names-in-entity-definitions :: Declare existing names
# spec: configure-specification-editor-link :: Editor link template setting
def read_documentation_settings(project_root: Path) -> DocumentationSettings:
    """Read the settings; a missing file, table or key gives the default."""
    settings_file = project_root / PROJECT_SETTINGS_FILE_NAME
    if not settings_file.is_file():
        return DocumentationSettings()
    from veloiq_framework.extension_registry import _load_toml
    table = _load_toml(settings_file).get(DOCUMENTATION_TABLE_NAME, {})
    declared_names = table.get(EXISTING_NAMES_SETTING, [])
    if not isinstance(declared_names, list):
        declared_names = [declared_names]  # validation reports it as a wrong entry
    return DocumentationSettings(require_feature_data=bool(table.get(REQUIRE_FEATURE_DATA_SETTING, True)),
                                 existing_names=tuple(str(name) for name in declared_names),
                                 color_mode_switch_name=str(table.get(COLOR_MODE_SWITCH_NAME_SETTING, "")),
                                 editor_link_template=str(table.get(EDITOR_LINK_TEMPLATE_SETTING, "")),
                                 extra_editors=tuple(editor for editor in table.get(EXTRA_EDITORS_SETTING, []) if isinstance(editor, dict)))

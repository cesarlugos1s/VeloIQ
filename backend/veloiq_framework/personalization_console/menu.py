"""Built-in application menu entry and route of the Personalization Console.

Like the System Configuration manifest, this is not an installed extension: the
generator appends it to the extensions list, so ``veloiq generate`` delivers
the page to the host app's frontend.
"""
from veloiq_framework.extension import VeloIQExtension


class _PersonalizationConsoleMenuManifest(VeloIQExtension):
    # Underscore, not hyphen: `routes` codegen builds a JS import identifier
    # from the extension name (see help/menu.py).
    name = "veloiq_personalization_console"
    modules_package = "veloiq_framework.personalization_console"
    frontend_components_dir = "personalization_console/frontend/components"

    routes = [
        {
            "path": "/personalization-console",
            "component": "PersonalizationConsole",
            "source": "PersonalizationConsole.tsx",
            "export": "default",
        },
    ]

    # No "roles": every signed-in user may open it (read-only without the Admin role).
    user_menu_items = [
        {
            "key": "veloiq-personalization-console",
            "label": "Personalization Console",
            "route": "/personalization-console",
            "group": "General Configuration",
            "icon": "ControlOutlined",
        },
    ]


def get_personalization_console_menu_manifest() -> VeloIQExtension:
    """Return the built-in Personalization Console manifest."""
    return _PersonalizationConsoleMenuManifest()

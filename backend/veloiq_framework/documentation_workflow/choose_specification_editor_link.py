"""Choose the code editor that the Edit button of the documentation site opens, and build the link to a specification file."""
from __future__ import annotations

import json
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

KNOWN_EDITORS_FILE = Path(__file__).resolve().parent / "specification_editors.json"
#: Link that opens the file with the application the operating system registers for it, used when no editor is found.
FILE_LINK_TEMPLATE = "file://{path}"
#: The same under WSL: a Windows browser or application reaches a Linux file by its network path.
WSL_FILE_LINK_TEMPLATE = "file://wsl.localhost/{wsl_distribution}{path}"
#: Example of the setting for a Windows editor under WSL, which the Linux PATH does not show.
WSL_EDITOR_LINK_EXAMPLE = "vscode://vscode-remote/wsl+{wsl_distribution}{{path}}:{{line}}"
LINK_PLACEHOLDERS = ("path", "line", "wsl_distribution")
PLACEHOLDER_PATTERN = re.compile(r"\{([^{}]*)\}")


@dataclass(frozen=True)
class EditorChoice:
    """The link template to use, the name of the editor it opens, and whether it was found on the machine."""
    link_template: str
    editor_name: str
    detected: bool = False


def running_under_wsl() -> bool:
    """True when the process runs inside Windows Subsystem for Linux."""
    if os.environ.get("WSL_DISTRO_NAME"):
        return True
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8").lower()
    except OSError:
        return False


def read_known_editors(extra_editors: tuple[dict, ...] = ()) -> list[dict]:
    """Return the framework's known editors followed by the ones the application adds."""
    framework_editors = json.loads(KNOWN_EDITORS_FILE.read_text(encoding="utf-8"))["editors"]
    return framework_editors + [editor for editor in extra_editors if editor.get("commands") and editor.get("link_template")]


# spec: configure-specification-editor-link :: Default editor from the installed editors
# spec: configure-specification-editor-link :: List of known editors
# spec: configure-specification-editor-link :: No known editor installed
# spec: configure-specification-editor-link :: The setting wins
def choose_specification_editor(configured_template: str = "", extra_editors: tuple[dict, ...] = (), wsl: bool | None = None) -> EditorChoice:
    """Return the configured template, else the first known editor found on the PATH, else a link to the file itself."""
    if configured_template:
        return EditorChoice(configured_template, "configured editor")
    under_wsl = running_under_wsl() if wsl is None else wsl
    for editor in read_known_editors(extra_editors):
        if any(shutil.which(command) for command in editor["commands"]):
            template = editor.get("wsl_link_template") if under_wsl and editor.get("wsl_link_template") else editor["link_template"]
            return EditorChoice(template, editor.get("name", editor["commands"][0]), detected=True)
    return EditorChoice(WSL_FILE_LINK_TEMPLATE if under_wsl else FILE_LINK_TEMPLATE, "operating system default")


def wsl_distribution_name() -> str:
    """Name of the WSL distribution, empty outside WSL."""
    return os.environ.get("WSL_DISTRO_NAME", "")


# spec: open-specification-in-editor-from-site-page :: Show the file path when the button is pressed
def windows_network_path(file_path: Path) -> str:
    """Return the Windows network path of a file when running under WSL (`\\\\wsl.localhost\\<distribution>\\...`), else an empty string."""
    distribution = wsl_distribution_name()
    if not distribution:
        return ""
    return "\\\\wsl.localhost\\" + distribution + str(file_path.resolve()).replace("/", "\\")


# spec: open-specification-in-editor-from-site-page :: Edit button on the page of a pending element
def build_editor_link(link_template: str, file_path: Path, line_number: int = 1) -> str:
    """Fill the placeholders of a link template with the absolute path (percent-encoded, keeping the slashes) and the line."""
    return (link_template.replace("{path}", quote(str(file_path.resolve()), safe="/"))
            .replace("{line}", str(line_number)).replace("{wsl_distribution}", quote(wsl_distribution_name())))


# spec: configure-specification-editor-link :: Say which editor a link opens
def describe_editor_choice(choice: EditorChoice, configured: bool, wsl: bool | None = None) -> str:
    """Return the line the site build prints: which editor the Edit buttons open, or that none was found and how to set one."""
    if configured:
        return "Edit buttons open the editor set by `editor_link_template`."
    if choice.detected:
        return f"Edit buttons open {choice.editor_name} (found on the PATH). Set `editor_link_template` in the [documentation] table of veloiq.toml to use another editor."
    message = ("No known code editor found: the Edit buttons open the file with the operating system's default application. "
               "Set `editor_link_template` in the [documentation] table of veloiq.toml to choose an editor.")
    if running_under_wsl() if wsl is None else wsl:
        message += (" Under WSL a Windows editor is not on the Linux PATH; for Visual Studio Code use "
                    f"editor_link_template = \"{WSL_EDITOR_LINK_EXAMPLE.format(wsl_distribution=wsl_distribution_name() or '<WSL distribution>')}\".")
    return message


# spec: configure-specification-editor-link :: Report an invalid template
def editor_link_template_problems(link_template: str) -> list[str]:
    """Return what is wrong with a link template; empty when it is usable (or not given)."""
    if not link_template:
        return []
    problems = []
    if "{path}" not in link_template:
        problems.append("editor_link_template must contain {path}")
    unknown = sorted({name for name in PLACEHOLDER_PATTERN.findall(link_template) if name not in LINK_PLACEHOLDERS})
    if unknown:
        problems.append(f"editor_link_template has unknown placeholders: {', '.join('{' + name + '}' for name in unknown)}; "
                        f"valid ones: {', '.join('{' + name + '}' for name in LINK_PLACEHOLDERS)}")
    return problems

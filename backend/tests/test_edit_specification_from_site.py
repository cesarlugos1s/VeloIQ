"""Tests of the Edit button of the documentation site, the choice of the editor and the opening of the built site."""
from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from veloiq_framework.documentation_workflow import choose_specification_editor_link as chooser
from veloiq_framework.documentation_workflow.build_documentation_site import SiteBuildResult, stage_documentation_site
from veloiq_framework.documentation_workflow.specification_front_matter import join_front_matter

SPEC_BODY = "## Purpose\n\nWhy.\n\n## ADDED Requirements\n\n### Requirement: Do it\nThe system SHALL do it.\n\n#### Scenario: Done\n- **WHEN** a\n- **THEN** b\n"


def write_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def make_openspec(tmp_path: Path) -> Path:
    """An applied feature and a feature of a pending change."""
    openspec = tmp_path / "openspec"
    write_file(openspec / "specs" / "features" / "applied-feature" / "spec.md", join_front_matter({"type": "feature"}, SPEC_BODY))
    change = openspec / "changes" / "pending-change"
    write_file(change / ".openspec.yaml", "schema: veloiq-docs\ncreated: 2026-12-15\n")
    write_file(change / "proposal.md", "## Why\n\nBecause it is needed for the test.\n")
    write_file(change / "specs" / "features" / "pending-feature" / "spec.md", join_front_matter({"type": "feature"}, SPEC_BODY))
    write_file(openspec / "CHANGELOG.md", "# Changelog\n")
    return openspec


def test_pending_element_page_links_to_its_file_at_the_first_requirement(tmp_path):
    openspec = make_openspec(tmp_path)
    stage_documentation_site(openspec, tmp_path / "build", "Demo", editor_link_template="myeditor://open?file={path}&line={line}")
    page = next((tmp_path / "build" / "docs" / "changes" / "pending-change").rglob("pending-feature.md")).read_text()
    spec_file = openspec / "changes" / "pending-change" / "specs" / "features" / "pending-feature" / "spec.md"
    expected_line = next(n for n, line in enumerate(spec_file.read_text().splitlines(), 1) if line.startswith("### Requirement:"))
    assert f'href="myeditor://open?file={spec_file.resolve()}&amp;line={expected_line}"' in page


def test_applied_element_page_copies_the_commands_of_a_change(tmp_path):
    openspec = make_openspec(tmp_path)
    stage_documentation_site(openspec, tmp_path / "build", "Demo", editor_link_template="myeditor://{path}")
    page = (tmp_path / "build" / "docs" / "features" / "applied-feature.md").read_text()
    assert "veloiq docs change new &lt;change-name&gt;&#10;veloiq docs element new features applied-feature --change &lt;change-name&gt;" in page
    assert "Applied specifications change only through a change" in page


def test_site_without_editor_link_has_no_edit_button(tmp_path):
    openspec = make_openspec(tmp_path)
    stage_documentation_site(openspec, tmp_path / "build", "Demo")
    assert "site-edit-button" not in (tmp_path / "build" / "docs" / "features" / "applied-feature.md").read_text()
    assert "edit_specification_button.js" in (tmp_path / "build" / "mkdocs.yml").read_text()
    assert (tmp_path / "build" / "docs" / "site-panels" / "edit_specification_button.js").is_file()


def test_configured_template_wins_over_detection(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: "/usr/bin/" + command)
    choice = chooser.choose_specification_editor("myeditor://{path}")
    assert choice.link_template == "myeditor://{path}" and not choice.detected


def test_first_installed_known_editor_in_order_of_preference_is_used(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: "/usr/bin/" + command if command in ("idea", "cursor") else None)
    assert chooser.choose_specification_editor(wsl=False).editor_name == "Cursor"
    monkeypatch.setattr(chooser.shutil, "which", lambda command: "/usr/bin/idea" if command == "idea" else None)
    choice = chooser.choose_specification_editor(wsl=False)
    assert choice.editor_name == "IntelliJ IDEA" and choice.detected and choice.link_template.startswith("idea://")


def test_wsl_uses_the_remote_form_of_the_link(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: "/usr/bin/code" if command == "code" else None)
    assert "vscode-remote/wsl+" in chooser.choose_specification_editor(wsl=True).link_template
    assert "vscode-remote" not in chooser.choose_specification_editor(wsl=False).link_template


def test_application_can_add_an_editor(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: "/usr/bin/myed" if command == "myed" else None)
    extra = ({"name": "My editor", "commands": ["myed"], "link_template": "myed://{path}:{line}"},)
    assert chooser.choose_specification_editor(extra_editors=extra, wsl=False).editor_name == "My editor"


def test_no_editor_found_links_to_the_file_itself(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: None)
    choice = chooser.choose_specification_editor(wsl=False)
    assert choice.link_template == chooser.FILE_LINK_TEMPLATE and not choice.detected


def test_no_editor_under_wsl_links_to_the_windows_network_path_and_explains(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: None)
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu-22.04")
    choice = chooser.choose_specification_editor(wsl=True)
    assert choice.link_template == chooser.WSL_FILE_LINK_TEMPLATE
    assert chooser.build_editor_link(choice.link_template, Path("/home/me/spec.md")) == "file://wsl.localhost/Ubuntu-22.04/home/me/spec.md"
    message = chooser.describe_editor_choice(choice, configured=False, wsl=True)
    assert "editor_link_template" in message and "vscode://vscode-remote/wsl+Ubuntu-22.04{path}:{line}" in message
    assert "WSL" not in chooser.describe_editor_choice(choice, configured=False, wsl=False)


def test_message_names_the_detected_editor(monkeypatch):
    monkeypatch.setattr(chooser.shutil, "which", lambda command: "/usr/bin/code" if command == "code" else None)
    choice = chooser.choose_specification_editor(wsl=False)
    assert "Visual Studio Code" in chooser.describe_editor_choice(choice, configured=False, wsl=False)


def test_link_encodes_the_path_and_fills_placeholders(tmp_path):
    spec_file = write_file(tmp_path / "a folder" / "spec.md", "x")
    link = chooser.build_editor_link("vscode://file{path}:{line}", spec_file, 7)
    assert link.endswith("/a%20folder/spec.md:7") and link.startswith("vscode://file/")


def test_invalid_templates_are_reported():
    assert chooser.editor_link_template_problems("") == []
    assert chooser.editor_link_template_problems("idea://open?file={path}&line={line}") == []
    assert any("{path}" in message for message in chooser.editor_link_template_problems("vscode://file/specification"))
    assert any("{folder}" in message for message in chooser.editor_link_template_problems("x://{path}{folder}"))


def _run_build(monkeypatch, tmp_path, arguments, home_page):
    from veloiq_framework.cli.main import cli
    opened = []
    monkeypatch.setattr("veloiq_framework.documentation_workflow.build_documentation_site.build_documentation_site",
                        lambda project_root, version, git_tag=None: SiteBuildResult("built", home_page))
    monkeypatch.setattr("veloiq_framework.documentation_workflow.open_file_in_browser.open_file_in_browser", opened.append)
    result = CliRunner().invoke(cli, ["docs", "site", "build", "-C", str(tmp_path), "--product-version", "0.1.0", *arguments])
    assert result.exit_code == 0, result.output
    return opened


def test_build_opens_the_site_unless_told_not_to_or_not_built(monkeypatch, tmp_path):
    home_page = tmp_path / "index.html"
    assert _run_build(monkeypatch, tmp_path, [], home_page) == [home_page]
    assert _run_build(monkeypatch, tmp_path, ["--no-open"], home_page) == []
    assert _run_build(monkeypatch, tmp_path, [], None) == []


def test_pending_change_pages_have_edit_buttons_and_applied_change_pages_none(tmp_path):
    openspec = make_openspec(tmp_path)
    pending = openspec / "changes" / "pending-change"
    write_file(pending / "stories" / "a-story.md", "---\nname: a-story\ntype: story\n---\n## User story\n\nAs a user.\n")
    write_file(pending / "tasks.md", "## 1. Do\n\n- [ ] 1.1 Thing\n")
    write_file(openspec / "changes" / "archive" / "2026-01-01-done-change" / "proposal.md", "## Why\n\nAn old change that is applied.\n")
    stage_documentation_site(openspec, tmp_path / "build", "Demo", editor_link_template="myeditor://{path}:{line}")
    docs = tmp_path / "build" / "docs" / "changes"
    story_page = (docs / "pending-change" / "stories" / "a-story.md").read_text()
    assert f'href="myeditor://{(pending / "stories" / "a-story.md").resolve()}:1"' in story_page
    assert f'href="myeditor://{(pending / "tasks.md").resolve()}:1"' in (docs / "pending-change" / "tasks.md").read_text()
    assert "myeditor://" in (docs / "pending-change" / "index.md").read_text()
    assert "site-edit-button" not in (docs / "done-change" / "index.md").read_text()


def test_pending_edit_link_carries_the_paths_to_copy_and_show(tmp_path, monkeypatch):
    openspec = make_openspec(tmp_path)
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu-22.04")
    stage_documentation_site(openspec, tmp_path / "build", "Demo", editor_link_template="myeditor://{path}")
    page = next((tmp_path / "build" / "docs" / "changes" / "pending-change").rglob("pending-feature.md")).read_text()
    spec_file = openspec / "changes" / "pending-change" / "specs" / "features" / "pending-feature" / "spec.md"
    windows_path = "\\\\wsl.localhost\\Ubuntu-22.04" + str(spec_file.resolve()).replace("/", "\\")
    assert f'data-paths="{spec_file.resolve()}&#10;{windows_path}"' in page
    assert "Path of the file (copied):" in page


def test_pending_edit_link_has_only_the_linux_path_outside_wsl(tmp_path, monkeypatch):
    openspec = make_openspec(tmp_path)
    monkeypatch.delenv("WSL_DISTRO_NAME", raising=False)
    stage_documentation_site(openspec, tmp_path / "build", "Demo", editor_link_template="myeditor://{path}")
    page = next((tmp_path / "build" / "docs" / "changes" / "pending-change").rglob("pending-feature.md")).read_text()
    assert "wsl.localhost" not in page and "data-paths=" in page
    script = (tmp_path / "build" / "docs" / "site-panels" / "edit_specification_button.js").read_text()
    assert "a.site-edit-button[data-paths]" in script

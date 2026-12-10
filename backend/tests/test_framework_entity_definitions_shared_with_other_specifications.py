"""Specifications of extension packages and host applications point to the VeloIQ framework's entity definitions."""
from __future__ import annotations

from pathlib import Path

import pytest

from veloiq_framework.documentation_workflow import read_framework_entity_definitions as framework_definitions
from veloiq_framework.documentation_workflow.build_documentation_site import stage_documentation_site
from veloiq_framework.documentation_workflow.validate_documentation_change import validate_documentation_change

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIELDS_HEADER = "## Fields\n\n| Field | Description | Type | Required | Allowed values | Default |\n| --- | --- | --- | --- | --- | --- |\n"
RELATIONS_HEADER = ("\n## Relations\n\n| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |\n"
                    "| --- | --- | --- | --- | --- |\n")


def write_file(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def entity_definition(field_name: str, *relations: str) -> str:
    return FIELDS_HEADER + f"| {field_name} | A value | text | no | free text | none |\n" + RELATIONS_HEADER + "".join(f"{row}\n" for row in relations)


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project outside the framework, with one framework entity (`Connection`) available to it."""
    framework_file = write_file(tmp_path / "framework" / "Connection" / "definition.md", entity_definition("name"))
    monkeypatch.setattr(framework_definitions, "list_framework_definition_files", lambda: {"Connection": framework_file})
    root = tmp_path / "project" / "openspec"
    write_file(root / "specs" / "capabilities" / "run-flows" / "spec.md", "## Purpose\n\nRun flows.\n")
    return root


def add_feature(root: Path, requirement_lines: str) -> Path:
    change = root / "changes" / "add-flows"
    write_file(change / "proposal.md", "## Why\n\nFlows need a connection.\n")  # makes the change a pending one
    write_file(change / "specs" / "features" / "use-a-connection" / "spec.md",
               "---\nname: use-a-connection\ncapability: run-flows\n---\n## ADDED Requirements\n\n### Requirement: Use\n"
               f"The system SHALL use it.\n{requirement_lines}\n\n#### Scenario: Use\n- **WHEN** run\n- **THEN** used\n")
    return change


def add_entity(change: Path, name: str, definition: str, heading: str = "ADDED") -> None:
    folder = change / "specs" / "entity-definitions" / name
    write_file(folder / "spec.md", f"## {heading} Requirements\n\n### Requirement: Entity definition\nThe system SHALL keep {name}.\n")
    if definition:
        write_file(folder / "definition.md", definition)


def problems_of(root: Path, change: Path) -> list[str]:
    return [str(problem) for problem in validate_documentation_change(change, root / "specs")]


def test_a_requirement_points_to_a_field_of_a_framework_entity(project):
    assert problems_of(project, add_feature(project, "Data: Connection.name")) == []
    problems = problems_of(project, add_feature(project, "Data: Connection.colour"))
    assert any("field `colour` is not defined by entity `Connection`" in problem for problem in problems)


@pytest.mark.parametrize("relation_line", [
    "Relation: FlowStep > flow_step_uses_connection > Connection",
    "Relation: Connection > flow_step_uses_connection_reverse > FlowStep",
])
def test_a_relation_with_a_framework_entity_is_listed_by_the_project_alone(project, relation_line):
    change = add_feature(project, relation_line)
    add_entity(change, "FlowStep", entity_definition("name", "| FlowStep | flow_step_uses_connection | Connection | zero or more | one |"))
    assert problems_of(project, change) == []


def test_a_change_cannot_copy_a_framework_entity_but_can_remove_an_old_copy(project):
    change = add_feature(project, "Data: Connection.name")
    add_entity(change, "Connection", entity_definition("name"))
    assert any("is defined by the VeloIQ framework" in problem for problem in problems_of(project, change))

    write_file(project / "specs" / "entity-definitions" / "Connection" / "definition.md", entity_definition("old_name"))
    (change / "specs" / "entity-definitions" / "Connection" / "definition.md").unlink()
    add_entity(change, "Connection", "", heading="REMOVED")
    assert problems_of(project, change) == []


def test_the_project_keeps_using_its_own_copy_until_it_is_removed(project):
    write_file(project / "specs" / "entity-definitions" / "Connection" / "definition.md", entity_definition("old_name"))
    assert problems_of(project, add_feature(project, "Data: Connection.old_name")) == []


def test_an_entity_that_the_framework_does_not_define_is_not_found(project):
    problems = problems_of(project, add_feature(project, "Data: ApiTool.name"))
    assert any("entity `ApiTool` has no entity definition" in problem for problem in problems)


def test_the_site_shows_the_framework_entity_the_specification_points_to(project, tmp_path):
    add_feature(project, "Data: Connection.name\nRelation: Connection > flow_step_uses_connection_reverse > FlowStep")
    add_entity(project / "changes" / "add-flows", "FlowStep",
               entity_definition("name", "| FlowStep | flow_step_uses_connection | Connection | zero or more | one |"))
    stage_documentation_site(project, tmp_path / "staged", "Test")
    docs = tmp_path / "staged" / "docs"
    entity_page = (docs / "framework-entity-definitions" / "Connection.md").read_text()
    assert "Defined by the VeloIQ framework." in entity_page and "| name | A value |" in entity_page
    feature_page = (docs / "changes" / "add-flows" / "elements" / "features" / "use-a-connection.md").read_text()
    assert "framework-entity-definitions/Connection.md" in feature_page and "not defined" not in feature_page
    assert "Connection (VeloIQ framework)" in (tmp_path / "staged" / "mkdocs.yml").read_text()


def test_the_framework_specification_reads_only_its_own_definitions():
    assert framework_definitions.is_framework_specification(REPOSITORY_ROOT / "openspec" / "specs")
    assert framework_definitions.list_definition_files_shared_with(REPOSITORY_ROOT / "openspec" / "specs") == {}


def test_the_definitions_carried_by_the_package_match_the_specification():
    """Fails until `dev_tools/copy_entity_definitions_into_framework_package.py` is run after a definition changes."""
    specified = framework_definitions.list_definition_files_of_specification(REPOSITORY_ROOT / "openspec" / "specs")
    carried = {path.parent.name: path for path in framework_definitions.CARRIED_ENTITY_DEFINITIONS_FOLDER.glob("*/definition.md")}
    assert {name: path.read_text() for name, path in carried.items()} == {name: path.read_text() for name, path in specified.items()}

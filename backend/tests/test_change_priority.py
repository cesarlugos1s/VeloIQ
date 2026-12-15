"""Tests of the Priority of a change: recording, the default, validation and the kanban board."""
from __future__ import annotations

import json
import re

import pytest
import yaml

from veloiq_framework.documentation_workflow.build_specification_kanban_board import board_for_repo, write_specification_kanban_board
from veloiq_framework.documentation_workflow.record_priority_of_a_change import (
    ChangePriorityError, find_pending_or_archived_change_folder, priority_of_change, record_priority_of_change,
)
from veloiq_framework.documentation_workflow.validate_documentation_change import _priority_problems


def make_change(root, name, metadata, archived_date=None):
    parent = root / "openspec" / "changes" / ("archive" if archived_date else "")
    folder = parent / (f"{archived_date}-{name}" if archived_date else name)
    folder.mkdir(parents=True)
    (folder / ".openspec.yaml").write_text(yaml.safe_dump(metadata, sort_keys=False), encoding="utf-8")
    return folder


def test_change_without_recorded_priority_is_high(tmp_path):
    folder = make_change(tmp_path, "old-change", {"created": "2026-01-01"})
    assert priority_of_change(folder) == "high"


def test_record_priority_keeps_other_metadata(tmp_path):
    folder = make_change(tmp_path, "a-change", {"created": "2026-01-01", "affected_areas": ["alpha"]})
    record_priority_of_change(folder, "very-low")
    metadata = yaml.safe_load((folder / ".openspec.yaml").read_text(encoding="utf-8"))
    assert metadata == {"created": "2026-01-01", "affected_areas": ["alpha"], "x-priority": "very-low"}
    assert priority_of_change(folder) == "very-low"


def test_unknown_priority_is_refused_and_valid_ones_named(tmp_path):
    folder = make_change(tmp_path, "a-change", {"created": "2026-01-01"})
    with pytest.raises(ChangePriorityError, match="critical, high, medium, low, very-low"):
        record_priority_of_change(folder, "urgent")
    make_change(tmp_path, "bad-change", {"x-priority": "urgent"})
    assert _priority_problems(tmp_path / "openspec" / "changes" / "bad-change")
    assert not _priority_problems(folder)


def test_find_pending_then_archived_change(tmp_path):
    pending = make_change(tmp_path, "pending-change", {})
    archived = make_change(tmp_path, "done-change", {}, archived_date="2026-02-02")
    assert find_pending_or_archived_change_folder(tmp_path, "pending-change") == pending
    assert find_pending_or_archived_change_folder(tmp_path, "done-change") == archived
    with pytest.raises(ChangePriorityError):
        find_pending_or_archived_change_folder(tmp_path, "missing-change")


def test_board_cards_carry_priority_and_page_has_filter(tmp_path):
    make_change(tmp_path, "critical-change", {"created": "2026-03-01", "priority": "critical"})
    make_change(tmp_path, "default-change", {"created": "2026-03-02"})
    board = board_for_repo(tmp_path, tmp_path)
    priorities = {card["name"]: card["priority"] for card in board["cards"]}
    assert priorities == {"critical-change": "critical", "default-change": "high"}
    output = tmp_path / "board.html"
    write_specification_kanban_board([tmp_path], output)
    page = output.read_text(encoding="utf-8")
    assert 'id="prisel"' in page
    assert json.loads(re.search(r"const priorities = (\[.*?\]);", page).group(1))[0] == ["critical", "Critical"]


def test_priority_command_sets_and_refuses(tmp_path):
    from click.testing import CliRunner
    from veloiq_framework.cli.main import cli
    folder = make_change(tmp_path, "a-change", {"created": "2026-01-01"})
    ok = CliRunner().invoke(cli, ["docs", "change", "priority", "a-change", "low", "-C", str(tmp_path)])
    assert ok.exit_code == 0, ok.output
    assert priority_of_change(folder) == "low"
    bad = CliRunner().invoke(cli, ["docs", "change", "priority", "a-change", "urgent", "-C", str(tmp_path)])
    assert bad.exit_code != 0 and "very-low" in bad.output


def test_earlier_priority_key_is_read_and_replaced(tmp_path):
    folder = make_change(tmp_path, "a-change", {"created": "2026-01-01", "priority": "low"})
    assert priority_of_change(folder) == "low"
    record_priority_of_change(folder, "critical")
    assert yaml.safe_load((folder / ".openspec.yaml").read_text(encoding="utf-8")) == {"created": "2026-01-01", "x-priority": "critical"}

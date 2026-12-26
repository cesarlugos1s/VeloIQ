"""Moving personalizations between environments."""
from dataclasses import replace

from veloiq_framework.personalization_console import manage_personalization_transfer as transfer
from veloiq_framework.personalization_console.personalization_element_provider import (
    PersonalizationElementProvider, PersonalizationListingContext,
)
from veloiq_framework.personalization_console.personalization_transfer_contracts import (
    PersonalizationTransferSupport,
)


def test_an_import_adds_changes_and_refuses_and_only_stores_what_is_selected(monkeypatch):
    stored = {"old": {"text": "here"}, "same": {"text": "same"}}

    def store(key, definition, context):
        if key == "broken":
            raise RuntimeError("no")
        stored[key] = definition

    provider = PersonalizationElementProvider(
        "notes", "Notes", "behaviour", lambda context: [],
        transfer=PersonalizationTransferSupport(lambda key: None, stored.get, store))
    monkeypatch.setattr(transfer, "_writable_providers", lambda access: {"notes": provider})
    monkeypatch.setattr(transfer, "readable_model_fields", lambda access: {})
    entry = {"element_type_key": "notes", "definition": {"text": "there"}, "model_names": []}
    file = {"format": transfer.EXPORT_FORMAT, "entries": [
        {**entry, "transfer_key": "new"}, {**entry, "transfer_key": "old"},
        {**entry, "transfer_key": "same", "definition": {"text": "same", "note": None}},
        {**entry, "transfer_key": "lost", "model_names": ["nowhere"]}, {**entry, "transfer_key": "broken"}]}
    context = PersonalizationListingContext()

    rows = transfer.preview_import(context, file)
    assert [row["status"] for row in rows] == ["add", "change", "unchanged", "refused", "add"]
    results = transfer.import_elements(context, file, [0, 3, 4])
    assert [(row["index"], row["imported"]) for row in results] == [(0, True), (4, False)]
    assert stored["new"] == {"text": "there"} and stored["old"] == {"text": "here"}

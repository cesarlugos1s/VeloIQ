#!/usr/bin/env python3
"""Run the OpenAPI importer on vendor descriptions and report failures, lost request bodies, memory and time.

Give it downloaded files, or addresses (which need internet access). Each description is read in its own process with a memory limit, and
all of its operations are described, which is more than one import in the application asks for. Vendor files are not kept in the repository.

    python -I dev_tools/run_openapi_import_on_vendor_descriptions.py <file or address> [...]
"""
from __future__ import annotations

import json
import resource
import subprocess
import sys
import time

MEMORY_LIMIT_BYTES = 6 * 1024**3
PREVIEW_MEMORY_BUDGET_MEGABYTES = 2048
PREVIEW_TIME_BUDGET_SECONDS = 120


def peak_memory_megabytes() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


def measure_one_description(source: str) -> dict:
    """Preview and describe one description and compare the recorded request bodies with the declared ones."""
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES))
    from veloiq_framework.shared_connection_registry import openapi_operation_import as importer
    from veloiq_framework.shared_connection_registry.openapi_description_reading import load_openapi_description
    from veloiq_framework.shared_connection_registry.openapi_schema_expansion import follow_local_reference

    if "://" in source:
        content = importer.fetch_openapi_description(source)
    else:
        with open(source, encoding="utf-8-sig") as description_file:
            content = description_file.read()
    memory_before = peak_memory_megabytes()
    started = time.monotonic()
    preview = importer.preview_openapi_content(content)
    report = {"operations": len(preview["operations"]), "preview_seconds": round(time.monotonic() - started, 1),
              "preview_megabytes": peak_memory_megabytes() - memory_before}
    started = time.monotonic()
    answer = importer.describe_operations_of_description(content, preview["operations"])
    report["describe_seconds"] = round(time.monotonic() - started, 1)
    report["described"] = len(answer["operations"])
    schemas = [operation[key] for operation in answer["operations"] for key in ("parameters_schema", "response_schema") if operation[key]]
    report["largest_schema"] = max(map(len, schemas), default=0)
    report["stored_megabytes"] = round(sum(map(len, schemas)) / 1024**2, 1)

    description = load_openapi_description(content)
    declares_body = set()
    for path, method, path_item, operation in importer._iterate_operations(description, []):
        parameters = [follow_local_reference(parameter, description)
                      for parameter in [*(path_item.get("parameters") or []), *(operation.get("parameters") or [])]]
        if operation.get("requestBody") or any(parameter.get("in") in ("body", "formData") for parameter in parameters):
            declares_body.add((method.upper(), path))
    recorded_body = {(operation["method"], operation["path"]) for operation in answer["operations"]
                     if "body_content_type" in json.loads(operation["parameters_schema"] or "{}")}
    report["bodies_declared"] = len(declares_body)
    report["bodies_lost"] = len(declares_body - recorded_body)
    report["warnings"] = preview["warnings"][:3] + answer["warnings"][:3]
    report["peak_megabytes"] = peak_memory_megabytes()
    return report


def run_all(sources: list[str]) -> int:
    failures = 0
    for source in sources:
        child = subprocess.run([sys.executable, "-I", __file__, "--measure", source], capture_output=True, text=True, timeout=900)
        name = source.rsplit("/", 1)[-1]
        if child.returncode != 0:
            failures += 1
            print(f"{name:22} FAILED {(child.stderr.strip().splitlines() or ['no output'])[-1][:200]}")
            continue
        report = json.loads(child.stdout.strip().splitlines()[-1])
        over_budget = (report["preview_seconds"] > PREVIEW_TIME_BUDGET_SECONDS or report["preview_megabytes"] > PREVIEW_MEMORY_BUDGET_MEGABYTES
                       or report["bodies_lost"] or report["described"] != report["operations"] or report["largest_schema"] > 100_000)
        failures += bool(over_budget)
        warnings = report.pop("warnings")
        print(f"{name:22} {'CHECK ' if over_budget else 'ok    '}" + " ".join(f"{key}={value}" for key, value in report.items()))
        for warning in warnings[:2]:
            print(f"{'':29}{warning[:170]}")
    print(f"{len(sources)} descriptions, {failures} to check")
    return 1 if failures else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--measure"]:
        print(json.dumps(measure_one_description(sys.argv[2])))
    elif sys.argv[1:]:
        sys.exit(run_all(sys.argv[1:]))
    else:
        sys.exit(__doc__)

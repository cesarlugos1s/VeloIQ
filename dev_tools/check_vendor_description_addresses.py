#!/usr/bin/env python3
"""Report the shipped vendor description addresses that no longer answer. It needs internet access; only the first byte is asked for.

    python -I dev_tools/check_vendor_description_addresses.py
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

VENDOR_DESCRIPTIONS_FILE = (Path(__file__).resolve().parent.parent
                            / "backend/veloiq_framework/shared_connection_registry/shipped_vendor_descriptions.json")
TIMEOUT_SECONDS = 40


def problem_of_address(address: str) -> str | None:
    """Return why *address* does not answer, or ``None`` when it does."""
    request = urllib.request.Request(address, headers={"Range": "bytes=0-0", "User-Agent": "veloiq-address-check"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 (addresses of the shipped list)
            response.read(1)
        return None
    except Exception as problem:  # any failure is reported, whatever its kind
        return str(problem)


def main() -> int:
    vendors = json.loads(VENDOR_DESCRIPTIONS_FILE.read_text(encoding="utf-8"))["vendors"]
    failures = 0
    for vendor in vendors:
        problem = problem_of_address(vendor["address"])
        if problem:
            failures += 1
            print(f"FAILS  {vendor['name']}: {vendor['address']} ({problem})")
    print(f"{len(vendors) - failures} of {len(vendors)} addresses answer")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

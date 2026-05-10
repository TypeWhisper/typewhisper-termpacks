#!/usr/bin/env python3
"""Assemble individual term pack JSON files into a single termpacks.json registry."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


# Built-in pack IDs used by TypeWhisper macOS and Windows. Remote packs must not
# reuse these IDs, because the apps treat local built-ins as the authoritative
# source for them.
BUILTIN_IDS = {
    "web-dev",
    "ios-macos",
    "devops",
    "data-ai",
    "design",
    "dotnet",
    "gamedev",
    "mobile",
    "security",
    "databases",
    "medical",
    "finance",
    "music",
}

REQUIRED_FIELDS = {"id", "name", "description", "icon", "version", "author"}


def validate_pack(pack: dict[str, Any], filename: str) -> list[str]:
    errors: list[str] = []

    for field in REQUIRED_FIELDS:
        if field not in pack or not pack[field]:
            errors.append(f"{filename}: missing required field '{field}'")

    pack_id = pack.get("id", "")
    terms = pack.get("terms", [])
    corrections = pack.get("corrections", [])

    if pack_id in BUILTIN_IDS:
        errors.append(f"{filename}: ID '{pack_id}' collides with a built-in pack")

    if not isinstance(terms, list):
        errors.append(f"{filename}: 'terms' must be a list")
        terms = []

    if not isinstance(corrections, list):
        errors.append(f"{filename}: 'corrections' must be a list")
        corrections = []

    if not terms and not corrections:
        errors.append(f"{filename}: must have at least 'terms' or 'corrections'")

    if "requiresCommercialLicense" in pack and not isinstance(pack["requiresCommercialLicense"], bool):
        errors.append(f"{filename}: 'requiresCommercialLicense' must be a boolean")

    seen_terms: set[str] = set()
    for term in terms:
        if not isinstance(term, str) or not term.strip():
            errors.append(f"{filename}: invalid term entry")
            continue
        lower = term.lower()
        if lower in seen_terms:
            errors.append(f"{filename}: duplicate term '{term}'")
        seen_terms.add(lower)

    seen_corrections: set[str] = set()
    for correction in corrections:
        if (
            not isinstance(correction, dict)
            or not isinstance(correction.get("original"), str)
            or not isinstance(correction.get("replacement"), str)
        ):
            errors.append(f"{filename}: invalid correction entry")
            continue
        key = f"{correction['original'].lower()}|{correction['replacement'].lower()}"
        if key in seen_corrections:
            errors.append(
                f"{filename}: duplicate correction '{correction['original']}' -> '{correction['replacement']}'"
            )
        seen_corrections.add(key)

    version = pack.get("version", "")
    if version:
        parts = version.split(".")
        if len(parts) < 2 or not all(part.isdigit() for part in parts):
            errors.append(f"{filename}: version '{version}' is not valid semver")

    for field in ("names", "descriptions"):
        if field in pack and not isinstance(pack[field], dict):
            errors.append(f"{filename}: '{field}' must be an object")

    return errors


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    termpacks_dir = repo_root / "termpacks"

    if not termpacks_dir.exists():
        print("Error: termpacks/ directory not found", file=sys.stderr)
        sys.exit(1)

    packs: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    all_errors: list[str] = []

    for pack_file in sorted(termpacks_dir.glob("*.json")):
        try:
            with pack_file.open(encoding="utf-8") as file:
                pack = json.load(file)
        except json.JSONDecodeError as error:
            all_errors.append(f"{pack_file.name}: invalid JSON - {error}")
            continue

        errors = validate_pack(pack, pack_file.name)
        all_errors.extend(errors)

        if errors:
            continue

        pack_id = pack["id"]
        if pack_id in seen_ids:
            all_errors.append(f"{pack_file.name}: duplicate ID '{pack_id}' across packs")
            continue

        seen_ids.add(pack_id)
        packs.append(pack)

    if all_errors:
        print("Validation errors:", file=sys.stderr)
        for error in all_errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)

    packs.sort(key=lambda pack: pack["id"])
    registry = {"schemaVersion": 1, "packs": packs}
    output = json.dumps(registry, indent=2, ensure_ascii=False) + "\n"

    if len(sys.argv) > 1:
        output_path = Path(sys.argv[1])
        output_path.write_text(output, encoding="utf-8")
        print(f"Wrote {len(packs)} pack(s) to {output_path}")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()

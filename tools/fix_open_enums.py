#!/usr/bin/env python3
"""
Post-generation fix for enums the API adds values to over time.

The generated check functions raise TypeError on any value outside the enum,
so a response that carries a value added to the API after the SDK was generated
cannot be parsed at all. For the enums listed in OPEN_ENUMS, the check returns
an unknown value as is instead of raising.

Run after: make regenerate (after fix_nullable_enums.py)
Usage: python tools/fix_open_enums.py
"""

from pathlib import Path

OPEN_ENUMS = {
    "audit_item_type.py": "AuditItemType",
}

RAISE_PREFIX = '    raise TypeError(f"Unexpected value {value!r}.'
TYPING_IMPORT = "from typing import Literal\n"


def open_enum(content: str, type_name: str) -> str | None:
    """Return the patched module, or None if it is already patched or has no raising check."""
    lines = content.split("\n")
    raise_indexes = [index for index, line in enumerate(lines) if line.startswith(RAISE_PREFIX)]
    if len(raise_indexes) != 1 or TYPING_IMPORT not in content:
        return None

    lines[raise_indexes[0]] = f"    return cast({type_name}, value)"
    return "\n".join(lines).replace(TYPING_IMPORT, "from typing import Literal, cast\n", 1)


def main() -> int:
    models_dir = Path("rootly_sdk/models")

    if not models_dir.exists():
        print(f"Error: {models_dir} not found")
        return 1

    for filename, type_name in OPEN_ENUMS.items():
        filepath = models_dir / filename
        if not filepath.exists():
            print(f"Error: {filepath} not found")
            return 1

        patched = open_enum(filepath.read_text(), type_name)
        if patched:
            filepath.write_text(patched)
            print(f"Opened: {filename}")
        elif "return cast(" not in filepath.read_text():
            print(f"Error: {filename} has no check to open")
            return 1

    return 0


if __name__ == "__main__":
    exit(main())

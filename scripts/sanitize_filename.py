#!/usr/bin/env python3
"""Sanitize Windows-safe filenames for Obsidian notes."""

from __future__ import annotations

import argparse
import re

INVALID_CHARS = set('<>:"/\\|?*')
RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def sanitize_filename(
    value: str | None,
    default: str = "PDF Note",
    max_length: int = 120,
    extension: str | None = None,
) -> str:
    """Return a concise filename stem or filename safe for Windows paths."""

    text = (value or "").strip()
    text = "".join("_" if char in INVALID_CHARS or ord(char) < 32 else char for char in text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"_+", "_", text)
    text = text.strip(" ._")

    if extension and text.lower().endswith(extension.lower()):
        text = text[: -len(extension)].rstrip(" ._")

    if not text:
        text = default

    if text.upper() in RESERVED_NAMES:
        text = f"{text}_note"

    if max_length > 0 and len(text) > max_length:
        text = text[:max_length].rstrip(" ._")

    return f"{text}{extension}" if extension else text


def main() -> int:
    parser = argparse.ArgumentParser(description="Sanitize a Windows-safe filename.")
    parser.add_argument("name")
    parser.add_argument("--default", default="PDF Note")
    parser.add_argument("--max-length", type=int, default=120)
    parser.add_argument("--extension", default="")
    args = parser.parse_args()

    print(
        sanitize_filename(
            args.name,
            default=args.default,
            max_length=args.max_length,
            extension=args.extension or None,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

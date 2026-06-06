#!/usr/bin/env python3
"""Create an Obsidian Markdown note safely inside a vault."""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

from sanitize_filename import sanitize_filename


MODE_TAGS = {
    "quick": "quick-note",
    "deep": "reading-note",
    "literature": "literature-note",
    "exam": "course-note",
    "implementation": "method-note",
}


def yaml_scalar(value: str | int | None) -> str:
    if value is None or value == "":
        value = "unknown"
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def parse_default_vault(skill_dir: Path) -> Path | None:
    local_paths = skill_dir / "references" / "local-paths.md"
    if not local_paths.exists():
        return None
    text = local_paths.read_text(encoding="utf-8")
    match = re.search(r"## Default Obsidian vault\s+```text\s+(.+?)\s+```", text, re.S)
    if not match:
        return None
    path_text = match.group(1).strip().strip('"')
    return Path(path_text) if path_text else None


def default_note_subdir(source_type: str, mode: str) -> str:
    source = source_type.lower()
    if mode == "literature" or "paper" in source:
        return "Literature Notes"
    if mode == "exam" or "course" in source or "slide" in source:
        return "Course Notes"
    if mode == "implementation" or "method" in source or "protocol" in source:
        return "Method Notes"
    return "Reading Notes"


def short_title(title: str) -> str:
    title = title.strip()
    if not title or title.lower() == "unknown":
        return "PDF Note"
    words = re.split(r"\s+", title)
    return " ".join(words[:10])


def default_filename(title: str, authors: list[str], year: str, source_type: str) -> str:
    title_part = short_title(title)
    year_part = year if year and year.lower() != "unknown" else date.today().isoformat()
    first_author = next((author for author in authors if author.lower() != "unknown"), "")
    if ("paper" in source_type.lower() or first_author) and first_author:
        return f"{year_part} - {first_author} - {title_part}"
    return f"{year_part} - {title_part}"


def unique_note_path(directory: Path, filename: str, overwrite: bool) -> Path:
    candidate = directory / filename
    if overwrite or not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    counter = 2
    while True:
        next_candidate = directory / f"{stem} ({counter}){suffix}"
        if not next_candidate.exists():
            return next_candidate
        counter += 1


def build_frontmatter(
    *,
    title: str,
    source_type: str,
    authors: list[str],
    year: str,
    doi: str,
    pdf_path: Path,
    note_path: Path,
    mode: str,
    aliases: list[str],
) -> str:
    tags = ["pdf-note"]
    if MODE_TAGS.get(mode):
        tags.append(MODE_TAGS[mode])
    lines = [
        "---",
        f"title: {yaml_scalar(title)}",
        f"source_type: {yaml_scalar(source_type)}",
        "authors:",
    ]
    for author in authors or ["unknown"]:
        lines.append(f"  - {yaml_scalar(author)}")
    lines.extend(
        [
            f"year: {yaml_scalar(year)}",
            f"doi: {yaml_scalar(doi)}",
            f"pdf_path: {yaml_scalar(str(pdf_path.resolve()))}",
            f"note_path: {yaml_scalar(str(note_path.resolve()))}",
            f"created: {yaml_scalar(date.today().isoformat())}",
            'status: "processed"',
            f"reading_mode: {yaml_scalar(mode)}",
            "tags:",
        ]
    )
    for tag in tags:
        lines.append(f"  - {tag}")
    lines.append("aliases:")
    for alias in aliases or [short_title(title)]:
        lines.append(f"  - {yaml_scalar(alias)}")
    lines.append("---")
    return "\n".join(lines)


def default_body(title: str, mode: str) -> str:
    return f"""# {title or "PDF Note"}

> [!summary]
> Summary pending. Fill this note after triaging the extracted PDF text.

## 1. Triage

- Document type: unknown
- Extraction quality: unknown
- Page-level evidence: not page-resolved

## 2. Notes

- Reading mode: {mode}

## 3. Questions to follow up

- [ ] Review extracted pages and replace this placeholder with a structured note.
"""


def create_note(args: argparse.Namespace) -> dict[str, str]:
    skill_dir = Path(__file__).resolve().parents[1]
    pdf_path = Path(args.pdf).expanduser()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    vault_path = Path(args.vault).expanduser() if args.vault else parse_default_vault(skill_dir)
    if not vault_path:
        raise ValueError("vault_path is required and no references/local-paths.md default was found.")
    if not vault_path.exists():
        raise FileNotFoundError(f"Vault not found: {vault_path}")

    mode = args.mode or "deep"
    source_type = args.source_type or "unknown"
    note_subdir = args.note_subdir or default_note_subdir(source_type, mode)
    note_dir = vault_path / note_subdir
    note_dir.mkdir(parents=True, exist_ok=True)

    authors = args.author or ["unknown"]
    title = args.title or "unknown"
    stem = args.output_filename or default_filename(title, authors, args.year or "unknown", source_type)
    filename = sanitize_filename(stem, extension=".md")
    note_path = unique_note_path(note_dir, filename, args.overwrite)

    body = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else default_body(title, mode)
    frontmatter = build_frontmatter(
        title=title,
        source_type=source_type,
        authors=authors,
        year=args.year or "unknown",
        doi=args.doi or "unknown",
        pdf_path=pdf_path,
        note_path=note_path,
        mode=mode,
        aliases=args.alias or [],
    )
    content = f"{frontmatter}\n\n{body.strip()}\n"

    if not args.dry_run:
        note_path.write_text(content, encoding="utf-8")

    return {
        "note_path": str(note_path.resolve()),
        "pdf_path": str(pdf_path.resolve()),
        "mode": mode,
        "written": str(not args.dry_run).lower(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create an Obsidian note without overwriting existing notes.")
    parser.add_argument("--pdf", required=True, help="Source PDF path.")
    parser.add_argument("--vault", help="Obsidian vault path. Falls back to references/local-paths.md.")
    parser.add_argument("--note-subdir", help="Folder inside the vault.")
    parser.add_argument("--mode", choices=["quick", "deep", "literature", "exam", "implementation"], default="deep")
    parser.add_argument("--source-type", default="unknown")
    parser.add_argument("--title", default="unknown")
    parser.add_argument("--author", action="append")
    parser.add_argument("--year", default="unknown")
    parser.add_argument("--doi", default="unknown")
    parser.add_argument("--alias", action="append")
    parser.add_argument("--output-filename")
    parser.add_argument("--body-file")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    print(json.dumps(create_note(args), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Extract page-level text and basic metadata from a PDF."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def load_reader(pdf_path: Path):
    try:
        from pypdf import PdfReader
    except ImportError:
        print(
            "Missing dependency: pypdf. Use the Codex bundled Python runtime or install pypdf.",
            file=sys.stderr,
        )
        raise SystemExit(2)

    return PdfReader(str(pdf_path))


def clean_text(text: str | None) -> str:
    text = text or ""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def metadata_to_dict(metadata: Any) -> dict[str, str]:
    if not metadata:
        return {}
    result: dict[str, str] = {}
    for key, value in dict(metadata).items():
        normalized = str(key).lstrip("/")
        result[normalized] = str(value)
    return result


def find_captions(page_text: str) -> list[str]:
    captions: list[str] = []
    pattern = re.compile(r"(?im)^\s*((?:fig(?:ure)?|table)\s+\d+[a-z]?\s*[:.\-].{0,500})")
    for match in pattern.finditer(page_text):
        captions.append(re.sub(r"\s+", " ", match.group(1)).strip())
    return captions


def extract_pdf(pdf_path: Path, max_pages: int | None = None) -> dict[str, Any]:
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if not pdf_path.is_file():
        raise ValueError(f"PDF path is not a file: {pdf_path}")

    reader = load_reader(pdf_path)
    encrypted = bool(getattr(reader, "is_encrypted", False))
    if encrypted:
        try:
            reader.decrypt("")
        except Exception:
            pass

    page_count = len(reader.pages)
    limit = page_count if not max_pages or max_pages < 1 else min(page_count, max_pages)
    pages: list[dict[str, Any]] = []
    total_chars = 0
    captions: list[dict[str, Any]] = []

    for index in range(limit):
        page_number = index + 1
        try:
            text = clean_text(reader.pages[index].extract_text())
            error = None
        except Exception as exc:
            text = ""
            error = f"{type(exc).__name__}: {exc}"
        total_chars += len(text)
        page_captions = find_captions(text)
        for caption in page_captions:
            captions.append({"page": page_number, "caption": caption})
        pages.append(
            {
                "page": page_number,
                "char_count": len(text),
                "text": text,
                "captions": page_captions,
                "error": error,
            }
        )

    average_chars = total_chars / max(limit, 1)
    if average_chars >= 1000:
        extraction_quality = "good"
    elif average_chars >= 120:
        extraction_quality = "partial"
    else:
        extraction_quality = "poor"

    return {
        "pdf_path": str(pdf_path.resolve()),
        "page_count": page_count,
        "pages_extracted": limit,
        "encrypted": encrypted,
        "text_based": average_chars >= 120,
        "ocr_may_be_required": average_chars < 120,
        "extraction_quality": extraction_quality,
        "average_chars_per_page": round(average_chars, 1),
        "metadata": metadata_to_dict(getattr(reader, "metadata", None)),
        "captions": captions,
        "pages": pages,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract page-level text from a PDF.")
    parser.add_argument("pdf_path")
    parser.add_argument("--out", help="Optional JSON output path.")
    parser.add_argument("--max-pages", type=int, default=0)
    args = parser.parse_args()

    data = extract_pdf(Path(args.pdf_path), max_pages=args.max_pages or None)
    payload = json.dumps(data, ensure_ascii=False, indent=2)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
        print(str(out_path.resolve()))
    else:
        print(payload)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Extract large embedded images from selected PDF pages for Obsidian notes."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path

from sanitize_filename import sanitize_filename


def parse_pages(value: str, page_count: int) -> list[int]:
    if not value:
        return list(range(1, page_count + 1))
    pages: set[int] = set()
    for part in value.split(","):
        item = part.strip()
        if not item:
            continue
        if "-" in item:
            left, right = item.split("-", 1)
            start = int(left)
            end = int(right)
            pages.update(range(start, end + 1))
        else:
            pages.add(int(item))
    return [page for page in sorted(pages) if 1 <= page <= page_count]


def image_info(data: bytes) -> dict[str, object]:
    try:
        from PIL import Image

        with Image.open(io.BytesIO(data)) as image:
            return {
                "width": image.width,
                "height": image.height,
                "format": image.format,
            }
    except Exception:
        return {"width": None, "height": None, "format": None}


def obsidian_embed(path: Path, vault: Path | None) -> str:
    if vault:
        try:
            rel = path.resolve().relative_to(vault.resolve())
            return f"![[{rel.as_posix()}]]"
        except ValueError:
            pass
    return f"![{path.name}]({path.as_posix()})"


def extract_images(args: argparse.Namespace) -> dict[str, object]:
    try:
        from pypdf import PdfReader
    except ImportError:
        raise SystemExit("Missing dependency: pypdf")

    pdf_path = Path(args.pdf).expanduser()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    vault = Path(args.vault).expanduser() if args.vault else None
    if vault and not vault.exists():
        raise FileNotFoundError(f"Vault not found: {vault}")

    if args.out_dir:
        out_dir = Path(args.out_dir).expanduser()
    elif vault:
        out_dir = vault / "_asset" / "pdf-extracts" / sanitize_filename(pdf_path.stem, max_length=80)
    else:
        out_dir = pdf_path.parent / f"{sanitize_filename(pdf_path.stem, max_length=80)}-images"
    out_dir.mkdir(parents=True, exist_ok=True)

    reader = PdfReader(str(pdf_path))
    pages = parse_pages(args.pages, len(reader.pages))
    saved: list[dict[str, object]] = []
    warnings: list[str] = []

    for page_no in pages:
        page = reader.pages[page_no - 1]
        images = list(getattr(page, "images", []))
        images.sort(key=lambda image: len(getattr(image, "data", b"")), reverse=True)
        count = 0
        for image in images:
            data = getattr(image, "data", b"")
            if len(data) < args.min_bytes:
                continue
            count += 1
            if count > args.max_images_per_page:
                break

            source_name = getattr(image, "name", "") or "image.png"
            suffix = Path(source_name).suffix.lower() or ".png"
            stem = sanitize_filename(args.prefix or pdf_path.stem, max_length=60)
            out_path = out_dir / f"{stem}-p{page_no:03d}-{count:02d}{suffix}"
            out_path.write_bytes(data)
            info = image_info(data)
            saved.append(
                {
                    "page": page_no,
                    "index": count,
                    "source_name": source_name,
                    "path": str(out_path.resolve()),
                    "obsidian_embed": obsidian_embed(out_path, vault),
                    "bytes": len(data),
                    **info,
                }
            )
        if images and count == 0:
            warnings.append(
                f"Page {page_no} had {len(images)} image object(s), but none met min_bytes={args.min_bytes}."
            )
        if not images:
            warnings.append(f"Page {page_no} had no extractable embedded image objects.")

    return {
        "pdf_path": str(pdf_path.resolve()),
        "out_dir": str(out_dir.resolve()),
        "pages": pages,
        "saved": saved,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract large embedded images from selected PDF pages.")
    parser.add_argument("pdf")
    parser.add_argument("--vault", help="Obsidian vault path for relative embeds.")
    parser.add_argument("--out-dir", help="Output directory. Defaults to vault/_asset/pdf-extracts/<pdf-stem>.")
    parser.add_argument("--pages", default="1", help="Pages to inspect, e.g. 1,3-5. Default: 1.")
    parser.add_argument("--min-bytes", type=int, default=20_000)
    parser.add_argument("--max-images-per-page", type=int, default=2)
    parser.add_argument("--prefix", help="Filename prefix for extracted images.")
    args = parser.parse_args()

    print(json.dumps(extract_images(args), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

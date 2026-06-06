#!/usr/bin/env python3
"""Render a PDF overview figure page as a screenshot for Obsidian notes."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from sanitize_filename import sanitize_filename


COMMON_PDFTOCAIRO_PATHS = [
    r"D:\lex\texlive\2023\bin\windows\pdftocairo.exe",
    r"C:\texlive\2023\bin\windows\pdftocairo.exe",
    r"C:\texlive\2024\bin\windows\pdftocairo.exe",
    r"C:\texlive\2025\bin\windows\pdftocairo.exe",
    r"C:\texlive\2026\bin\windows\pdftocairo.exe",
]


def find_pdftocairo(explicit: str | None = None) -> str:
    if explicit:
        candidate = Path(explicit)
        if candidate.exists():
            return str(candidate)
        raise FileNotFoundError(f"pdftocairo not found: {explicit}")

    found = shutil.which("pdftocairo")
    if found:
        return found

    for candidate in COMMON_PDFTOCAIRO_PATHS:
        if Path(candidate).exists():
            return candidate

    raise FileNotFoundError(
        "pdftocairo was not found. Install Poppler/TeX Live or fall back to embedded image extraction."
    )


def obsidian_embed(path: Path, vault: Path | None) -> str:
    if vault:
        try:
            rel = path.resolve().relative_to(vault.resolve())
            return f"![[{rel.as_posix()}]]"
        except ValueError:
            pass
    return f"![{path.name}]({path.as_posix()})"


def parse_crop(value: str | None, width: int, height: int) -> tuple[int, int, int, int] | None:
    if not value:
        return None
    parts = [float(part.strip()) for part in value.split(",")]
    if len(parts) != 4:
        raise ValueError("--crop must be left,top,right,bottom")

    if all(0 <= part <= 1 for part in parts):
        left, top, right, bottom = parts
        return (
            round(left * width),
            round(top * height),
            round(right * width),
            round(bottom * height),
        )

    left, top, right, bottom = [round(part) for part in parts]
    return left, top, right, bottom


def crop_image(path: Path, crop: str | None) -> dict[str, object]:
    from PIL import Image

    with Image.open(path) as image:
        original_size = image.size
        box = parse_crop(crop, image.width, image.height)
        if not box:
            return {"width": image.width, "height": image.height, "crop": None}

        left, top, right, bottom = box
        left = max(0, min(left, image.width - 1))
        top = max(0, min(top, image.height - 1))
        right = max(left + 1, min(right, image.width))
        bottom = max(top + 1, min(bottom, image.height))
        cropped = image.crop((left, top, right, bottom))
        cropped.save(path)
        return {
            "width": cropped.width,
            "height": cropped.height,
            "crop": [left, top, right, bottom],
            "original_width": original_size[0],
            "original_height": original_size[1],
        }


def render_overview(args: argparse.Namespace) -> dict[str, object]:
    pdf_path = Path(args.pdf).expanduser()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    vault = Path(args.vault).expanduser() if args.vault else None
    if vault and not vault.exists():
        raise FileNotFoundError(f"Vault not found: {vault}")

    if args.out_dir:
        out_dir = Path(args.out_dir).expanduser()
    elif vault:
        out_dir = vault / "_asset" / "pdf-overview-figures" / sanitize_filename(pdf_path.stem, max_length=80)
    else:
        out_dir = pdf_path.parent / f"{sanitize_filename(pdf_path.stem, max_length=80)}-overview"
    out_dir.mkdir(parents=True, exist_ok=True)

    prefix = sanitize_filename(args.prefix or pdf_path.stem, max_length=80)
    output_prefix = out_dir / f"{prefix}-p{args.page:03d}"
    pdftocairo = find_pdftocairo(args.pdftocairo)

    command = [
        pdftocairo,
        "-png",
        "-f",
        str(args.page),
        "-l",
        str(args.page),
        "-r",
        str(args.dpi),
        str(pdf_path),
        str(output_prefix),
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or completed.stdout.strip() or "pdftocairo failed")

    candidates = sorted(out_dir.glob(f"{output_prefix.name}*.png"), key=lambda path: path.stat().st_mtime)
    if not candidates:
        raise FileNotFoundError("pdftocairo completed but no PNG output was found.")
    rendered_path = candidates[-1]

    final_path = out_dir / f"{prefix}-overview-p{args.page:03d}.png"
    if final_path.exists():
        final_path.unlink()
    rendered_path.rename(final_path)

    image_meta = crop_image(final_path, args.crop)
    return {
        "pdf_path": str(pdf_path.resolve()),
        "page": args.page,
        "path": str(final_path.resolve()),
        "obsidian_embed": obsidian_embed(final_path, vault),
        "method": "pdftocairo-page-screenshot",
        "dpi": args.dpi,
        "pdftocairo": pdftocairo,
        "warnings": completed.stderr.strip().splitlines() if completed.stderr.strip() else [],
        **image_meta,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a PDF overview figure page as a screenshot.")
    parser.add_argument("pdf")
    parser.add_argument("--vault", help="Obsidian vault path for relative embeds.")
    parser.add_argument("--out-dir", help="Output directory. Defaults to vault/_asset/pdf-overview-figures/<pdf-stem>.")
    parser.add_argument("--page", type=int, required=True, help="PDF page containing the overview figure.")
    parser.add_argument("--dpi", type=int, default=180)
    parser.add_argument("--crop", help="Optional crop box as left,top,right,bottom. Use 0-1 ratios or pixels.")
    parser.add_argument("--prefix", help="Filename prefix for the screenshot.")
    parser.add_argument("--pdftocairo", help="Optional explicit path to pdftocairo.exe.")
    args = parser.parse_args()

    print(json.dumps(render_overview(args), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

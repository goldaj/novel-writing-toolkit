from __future__ import annotations

import argparse
import math
import json
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageDraw




def add_label(image: Image.Image, label: str, height: int = 40) -> Image.Image:
    result = Image.new("RGB", (image.width, image.height + height), "white")
    result.paste(image, (0, height))
    draw = ImageDraw.Draw(result)
    draw.text((12, 10), label, fill="black")
    return result


def combine_horizontal(left: Image.Image, right: Image.Image, label: str) -> Image.Image:
    h = max(left.height, right.height)
    canvas = Image.new("RGB", (left.width + right.width + 8, h), "white")
    canvas.paste(left, (0, 0))
    canvas.paste(right, (left.width + 8, 0))
    return add_label(canvas, label)


def contact_sheet(images: list[tuple[str, Path]], output: Path, columns: int = 2, thumb_width: int = 900) -> None:
    thumbs: list[Image.Image] = []
    for label, path in images:
        image = Image.open(path).convert("RGB")
        ratio = thumb_width / image.width
        thumb = image.resize((thumb_width, int(image.height * ratio)), Image.Resampling.LANCZOS)
        thumbs.append(add_label(thumb, label, 34))
    rows = math.ceil(len(thumbs) / columns)
    cell_w = max(i.width for i in thumbs)
    cell_h = max(i.height for i in thumbs)
    sheet = Image.new("RGB", (cell_w * columns, cell_h * rows), "#D0D0D0")
    for index, image in enumerate(thumbs):
        x = (index % columns) * cell_w
        y = (index // columns) * cell_h
        sheet.paste(image, (x, y))
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, quality=92)


def render(pdf_path: Path, output_dir: Path, scale: float, pairs: list[tuple[int, int, str]]) -> None:
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("Scale must be finite and positive")
    if output_dir.exists() and (not output_dir.is_dir() or any(output_dir.iterdir())):
        raise ValueError("Choose a new or empty output directory")
    doc = pdfium.PdfDocument(str(pdf_path))
    try:
        if not len(doc):
            raise ValueError("Empty PDF")
        seen = set()
        for left, right, label in pairs:
            if (type(left) is not int or type(right) is not int or not 1 <= left <= len(doc)
                    or not 1 <= right <= len(doc) or left == right or not isinstance(label, str)
                    or (left, right) in seen):
                raise ValueError("Invalid or duplicated page pair")
            seen.add((left, right))
        pages_dir = output_dir / "pages"
        spreads_dir = output_dir / "spreads"
        contacts_dir = output_dir / "contacts"
        for directory in (pages_dir, spreads_dir, contacts_dir):
            directory.mkdir(parents=True, exist_ok=True)
        page_paths: list[Path] = []
        for i in range(len(doc)):
            bitmap = doc[i].render(scale=scale)
            image = bitmap.to_pil().convert("RGB")
            path = pages_dir / f"page-{i+1:03d}.png"
            image.save(path)
            page_paths.append(path)
    finally:
        doc.close()
    spread_items: list[tuple[str, Path]] = []
    for left_no,right_no,label in pairs:
        left=Image.open(page_paths[left_no-1]).convert("RGB")
        right=Image.open(page_paths[right_no-1]).convert("RGB")
        spread=combine_horizontal(left,right,f"{label} - p{left_no:02d}/p{right_no:02d}")
        path=spreads_dir/f"spread-p{left_no:03d}-{right_no:03d}.png"
        spread.save(path)
        spread_items.append((label,path))

    for group_start in range(0,len(spread_items),4):
        group=spread_items[group_start:group_start+4]
        contact_sheet(group,contacts_dir/f"contact-{group_start//4+1:02d}.jpg",columns=2,thumb_width=900)
    print(f"Pages rendues : {len(page_paths)}")
    print(f"Doubles-pages rendues : {len(spread_items)}")
    print(f"Contacts : {math.ceil(len(spread_items)/4)}")
    print(f"Répertoire : {output_dir}")


def main() -> None:
    parser=argparse.ArgumentParser(description="Rend la maquette PDF en PNG pour QA visuelle.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--pairs", type=Path, help="JSON array of [left page, right page, label]; omit for page renders only")
    parser.add_argument("--scale",type=float,default=1.6)
    args=parser.parse_args()
    pairs = json.loads(args.pairs.read_text(encoding="utf-8")) if args.pairs else []
    try:
        render(args.pdf.resolve(), args.output_dir.resolve(), args.scale, pairs)
    except (ValueError, OSError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

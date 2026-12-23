"""Extracted verbatim audiobook split; explicit source and manifest, no text rewriting."""
from __future__ import annotations
import argparse
import re
from pathlib import Path
from audiobook_common import load_manifest

HEADING = re.compile(r"^(?:PROLOGUE|CHAPITRE\s+\d+|ÉPILOGUE)\s+—[^\r\n]*$", re.M)

def split(source: str, expected_sections: int, heading_pattern=HEADING) -> list[str]:
    matches = list(heading_pattern.finditer(source))
    if len(matches) != expected_sections or not matches:
        raise ValueError(f"Expected {expected_sections} section headings, got {len(matches)}")
    if matches[0].start() != 0:
        raise ValueError("Unassigned prefix before first heading; source reconstruction would fail")
    return [source[m.start():matches[i+1].start() if i+1 < len(matches) else len(source)]
            for i, m in enumerate(matches)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--heading-pattern", help="Override the original heading regex; multiline")
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="Check copies (default)")
    modes.add_argument("--write", action="store_true", help="Write chapter copies")
    p.add_argument("--force", action="store_true", help="Explicitly replace differing chapter copies")
    args = p.parse_args(argv)
    try:
        _, parts, protected = load_manifest(args.root, args.manifest)
        source = args.source.resolve()
        if source in protected:
            raise ValueError("Master must be separate from manifest and chapter paths")
        raw = source.read_bytes()
        pattern = re.compile(args.heading_pattern, re.M) if args.heading_pattern else HEADING
        chunks = split(raw.decode("utf-8"), len(parts), pattern)
        if "".join(chunks).encode("utf-8") != raw:
            raise ValueError("Source reconstruction failed")
        plan = []
        for part, chunk in zip(parts, chunks):
            if not chunk.startswith(part["heading"]):
                raise ValueError("Heading mismatch in " + part["id"])
            path = part["text"]
            content = chunk.encode("utf-8")
            equal = path.is_file() and path.read_bytes() == content
            if args.write and path.exists() and not equal and not args.force:
                raise ValueError("Chapter exists and differs: " + part["id"])
            plan.append((path, content, equal))
        if args.write:
            for path, content, equal in plan:
                if not equal:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(content)
        elif not all(equal for _, _, equal in plan):
            print("Missing or different sections")
            return 1
        print(f"OK: {len(parts)} sections, {len(raw)} original UTF-8 bytes, unchanged.")
        return 0
    except (OSError, UnicodeError, ValueError) as error:
        p.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())

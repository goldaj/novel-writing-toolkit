from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


DEFAULT_TARGET = Path(
    r"./manuscript.txt"
)

WORD_RE = re.compile(
    r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+(?:[’'\-][A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*"
)
HEADING_RE = re.compile(
    r"^(PROLOGUE|ÉPILOGUE|CHAPITRE ([1-9]|1[0-4]))(?:\s+—.*)?$",
    re.MULTILINE,
)

EXPECTED_HEADINGS = [
    "PROLOGUE — LA VALLÉE",
    "CHAPITRE 1 — ENTRER",
    "CHAPITRE 2 — LE PREMIER CHOC",
    "CHAPITRE 3 — CE QUI DÉRANGE",
    "CHAPITRE 4 — UNE MÉTHODE",
    "CHAPITRE 5 — LE DUEL STRATÉGIQUE",
    "CHAPITRE 6 — CEUX QU’ON COMMENCE À REGARDER",
    "CHAPITRE 7 — L’ARÈNE",
    "CHAPITRE 8 — IZANAMI",
    "CHAPITRE 9 — LA MATRICE DE CONCORDE",
    "CHAPITRE 10 — LE RETOUR",
    "CHAPITRE 11 — DE L’AUTRE CÔTÉ",
    "CHAPITRE 12 — LA MACHINE",
    "CHAPITRE 13 — CE QU’ON PRÉVOIT POUR ELLE",
    "CHAPITRE 14 — CHOISIR",
    "ÉPILOGUE — CE QUI RESTE OUVERT",
]

FORBIDDEN = [
    "CHAPITRE 2 — PARTIE",
    "\nBINÔMES\n",
    "Kaizen",
    "\ufffd",
    "Ã©",
    "â€™",
]

REQUIRED_CANON = [
    "Une personne ne revenait qu’une fois.",
    "La mort suivante de Sayaka serait définitive",
    "PROJECTION DYNASTIQUE",
    "PROTOCOLE DE SEUIL",
    "DÉCLARATION AUTHENTIFIÉE",
    "RÉVOCATION RÉSERVÉE AU PROFIL DÉCLARANT",
]


def configured_report(path: Path, profile: dict) -> dict:
    """Same mechanical final checks, with explicit project constraints."""
    if not isinstance(profile, dict):
        raise ValueError("Profile must be an object")
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="strict")
    headings_expected = profile.get("headings")
    if not isinstance(headings_expected, list) or not headings_expected or any(not isinstance(x, str) or not x.strip() for x in headings_expected):
        raise ValueError("headings must be a nonempty array of strings")
    pattern = profile.get("heading_pattern")
    if not isinstance(pattern, str) or not pattern:
        raise ValueError("Specify a heading_pattern regular expression")
    # Match line anchors on LF and CRLF without changing the source or its digest.
    heading_text = text.replace("\r\n", "\n")
    headings = [m.group(0) for m in re.finditer(pattern, heading_text, re.MULTILINE)]
    minimum_words = profile.get("minimum_words", 0)
    words_per_page = profile.get("words_per_page", 360)
    min_pages = profile.get("minimum_pages_exclusive")
    duplicate_length = profile.get("duplicate_paragraph_min_chars", 60)
    if any(type(n) is not int or n < 0 for n in (minimum_words, words_per_page, duplicate_length)) or not words_per_page or not duplicate_length:
        raise ValueError("Invalid numeric profile limits")
    if min_pages is not None and (type(min_pages) is not int or min_pages < 0):
        raise ValueError("Invalid minimum_pages_exclusive")
    for key in ("forbidden_phrases", "required_phrases"):
        values = profile.get(key, [])
        if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
            raise ValueError("Invalid phrase list: " + key)
    words = len(WORD_RE.findall(text))
    paragraphs = [re.sub(r"\s+", " ", p.strip()) for p in re.split(r"\n\s*\n", text) if p.strip()]
    duplicate_count = sum(count > 1 for count in Counter(p for p in paragraphs if len(p) >= duplicate_length).values())
    trailing = [index for index, line in enumerate(text.splitlines(), 1) if line != line.rstrip()]
    forbidden = [p for p in profile.get("forbidden_phrases", []) if p in text]
    missing = [p for p in profile.get("required_phrases", []) if p not in text]
    pages = words / words_per_page
    checks = {"utf8_strict": True, "expected_headings": headings == headings_expected,
              "heading_count": len(headings) == len(headings_expected),
              "minimum_words": words >= minimum_words,
              "minimum_pages_exclusive": min_pages is None or pages > min_pages,
              "no_forbidden_artifacts": not forbidden, "required_canon_present": not missing,
              "no_duplicate_long_paragraphs": duplicate_count == 0,
              "no_trailing_whitespace": not trailing, "no_tabs": "\t" not in text}
    return {"path": str(path), "sha256": hashlib.sha256(raw).hexdigest().upper(),
            "bytes": len(raw), "lexical_words": words,
            "estimated_pages": round(pages, 2), "words_per_page": words_per_page,
            "headings": headings, "forbidden_found": forbidden, "missing_canon": missing,
            "duplicate_long_paragraph_count": duplicate_count, "trailing_whitespace_lines": trailing,
            "checks": checks, "passed": all(checks.values())}


def main() -> None:
    parser = argparse.ArgumentParser(description="Contrôle final du manuscrit Résurrectés.")
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT_TARGET)
    parser.add_argument("--profile", type=Path, help="Explicit JSON editorial checks; omit for historical compatibility")
    args = parser.parse_args()
    if args.profile:
        report = configured_report(args.path, json.loads(args.profile.read_text(encoding="utf-8")))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        raise SystemExit(0 if report["passed"] else 1)

    raw = args.path.read_bytes()
    text = raw.decode("utf-8", errors="strict")
    lines = text.splitlines()
    headings = [m.group(0) for m in HEADING_RE.finditer(text)]
    lexical_words = len(WORD_RE.findall(text))

    paragraphs = [
        re.sub(r"\s+", " ", paragraph.strip())
        for paragraph in re.split(r"\n\s*\n", text)
        if paragraph.strip()
    ]
    long_paragraph_counts = Counter(
        paragraph for paragraph in paragraphs if len(paragraph) >= 60
    )
    duplicated_long_paragraphs = [
        paragraph
        for paragraph, count in long_paragraph_counts.items()
        if count > 1
    ]

    forbidden_found = [item for item in FORBIDDEN if item in text]
    missing_canon = [item for item in REQUIRED_CANON if item not in text]
    trailing_whitespace_lines = [
        index
        for index, line in enumerate(lines, start=1)
        if line != line.rstrip()
    ]

    conservative_words_per_page = 360
    estimated_pages = lexical_words / conservative_words_per_page
    checks = {
        "utf8_strict": True,
        "expected_headings": headings == EXPECTED_HEADINGS,
        "heading_count_16": len(headings) == 16,
        "word_count_at_least_108000": lexical_words >= 108_000,
        "more_than_300_pages_at_360_words_per_page": estimated_pages > 300,
        "no_forbidden_artifacts": not forbidden_found,
        "required_canon_present": not missing_canon,
        "no_duplicate_long_paragraphs": not duplicated_long_paragraphs,
        "no_trailing_whitespace": not trailing_whitespace_lines,
        "no_tabs": "\t" not in text,
    }

    report = {
        "path": str(args.path),
        "sha256": hashlib.sha256(raw).hexdigest().upper(),
        "bytes": len(raw),
        "lexical_words": lexical_words,
        "estimated_pages_at_330_words": round(lexical_words / 330, 2),
        "estimated_pages_at_360_words": round(estimated_pages, 2),
        "headings": headings,
        "forbidden_found": forbidden_found,
        "missing_canon": missing_canon,
        "duplicate_long_paragraph_count": len(duplicated_long_paragraphs),
        "trailing_whitespace_lines": trailing_whitespace_lines,
        "checks": checks,
        "passed": all(checks.values()),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

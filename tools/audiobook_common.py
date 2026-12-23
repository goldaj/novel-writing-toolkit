"""Shared explicit manifest contract for the extracted audiobook scripts."""
from __future__ import annotations

import json
from pathlib import Path


def load_manifest(root: Path, manifest: Path):
    root, manifest = root.resolve(), manifest.resolve()
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("Manifest requires a title")
    if any(c in data["title"] for c in "\r\n"):
        raise ValueError("Invalid title")
    parts = data.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 500:
        raise ValueError("Manifest requires 1 to 500 parts")
    ids, paths, normalized = set(), {manifest}, []
    for index, item in enumerate(parts):
        if not isinstance(item, dict):
            raise ValueError("Each part must be an object")
        ident, heading = item.get("id"), item.get("heading")
        if not isinstance(ident, str) or not ident or ident in ids:
            raise ValueError("Missing or repeated chapter id")
        if not isinstance(heading, str) or not heading.strip() or any(c in heading for c in "\r\n"):
            raise ValueError("Invalid chapter heading")
        ids.add(ident)
        result = {"id": ident, "heading": heading, "index": index}
        for key, suffix in (("text", ".txt"), ("audio", ".mp3")):
            name = item.get(key)
            if not isinstance(name, str) or Path(name).is_absolute() or any(c in name for c in "\r\n"):
                raise ValueError("Manifest paths must be relative local filenames")
            path = (root / name).resolve()
            if not path.is_relative_to(root) or path.suffix.lower() != suffix or path in paths:
                raise ValueError("Invalid or conflicting chapter path")
            paths.add(path)
            result[key] = path
        normalized.append(result)
    return data["title"], normalized, paths

"""Check chapter MP3s and assemble a chapter-indexed M4B using the extracted FFmpeg flow."""
from __future__ import annotations
import argparse
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from audiobook_common import load_manifest


def duration(path: Path) -> float:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
           "-of", "default=noprint_wrappers=1:nokey=1", str(path)]
    return float(subprocess.check_output(cmd, text=True).strip())


def ffescape(value: str) -> str:
    return value.replace("'", "'\\''")


def metadata_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace("=", "\\=").replace(";", "\\;").replace("#", "\\#").replace("\n", " ").replace("\r", " ")


def chapter_metadata(title, parts, durations):
    lines = [";FFMETADATA1", "title=" + metadata_escape(title),
             "album=" + metadata_escape(title), "genre=Audiobook"]
    position = 0
    for part, length in zip(parts, durations):
        end = position + round(length * 1000)
        lines.extend(["[CHAPTER]", "TIMEBASE=1/1000", f"START={position}",
                      f"END={end}", "title=" + metadata_escape(part["heading"])])
        position = end
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--output", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--force", action="store_true")
    args = p.parse_args(argv)
    if not shutil.which("ffprobe") or (not args.check and not shutil.which("ffmpeg")):
        p.error("Required FFmpeg or ffprobe executable not found")
    title, parts, protected = load_manifest(args.root, args.manifest)
    paths = [part["audio"] for part in parts]
    if any(not path.is_file() for path in paths):
        print("MP3 files not generated yet")
        return 1
    durations = [duration(path) for path in paths]
    if any(not math.isfinite(x) or x <= 0 for x in durations):
        raise ValueError("Invalid MP3 duration")
    print(f"OK: {len(paths)} MP3 chapters, {sum(durations)/3600:.2f} hours in total.")
    if args.check:
        return 0
    if not args.output:
        p.error("--output is required for assembly")
    target = args.output.resolve()
    if target.suffix.lower() != ".m4b" or target in protected:
        p.error("Output must be a separate M4B file")
    if target.exists() and not args.force:
        p.error("Target exists; use --force to overwrite")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".audiobook-", dir=target.parent) as temp:
        folder = Path(temp)
        listing = folder / "files.ffconcat"
        listing.write_text("ffconcat version 1.0\n" + "".join(
            f"file '{ffescape(item.as_posix())}'\n" for item in paths), encoding="utf-8")
        metadata = folder / "metadata.txt"
        metadata.write_text(chapter_metadata(title, parts, durations), encoding="utf-8")
        temporary = folder / "output.m4b"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-safe", "0", "-protocol_whitelist", "file", "-f", "concat", "-i", str(listing),
                        "-f", "ffmetadata", "-i", str(metadata), "-map", "0:a:0",
                        "-map_metadata", "1", "-map_chapters", "1", "-c:a", "aac",
                        "-b:a", "64k", "-movflags", "+faststart", str(temporary)], check=True)
        if temporary.stat().st_size < 1024:
            raise RuntimeError("Empty M4B output")
        temporary.replace(target)
    print("Created: " + str(target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

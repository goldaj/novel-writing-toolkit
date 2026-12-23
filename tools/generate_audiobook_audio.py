"""Generate local chapter MP3s using the extracted Kokoro rendering flow."""
from __future__ import annotations
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path
from audiobook_common import load_manifest

SAMPLE_RATE = 24_000

def segments(text: str, max_chars: int = 280):
    """Short passages. Non-English Kokoro may truncate long unsplit strings."""
    if type(max_chars) is not int or max_chars < 1:
        raise ValueError("max_chars must be positive")
    for paragraph in re.split(r"\n\s*\n", text):
        normalized = re.sub(r"\s+", " ", paragraph).strip()
        if not normalized:
            continue
        sentences = re.split(r"(?<=[.!?…])\s+", normalized)
        current = ""
        for sentence in sentences:
            if not sentence:
                continue
            words = sentence.split(" ")
            for word in words:
                if not word:
                    continue
                if len(word) > max_chars:
                    raise ValueError(f"Single token too long: {word[:60]!r}")
                if current and len(current) + len(word) + 1 > max_chars:
                    yield current
                    current = ""
                current = f"{current} {word}".strip()
        if current:
            yield current
            current = ""

def append_silence(wav, seconds: float) -> None:
    wav.writeframes(b"\x00\x00" * round(SAMPLE_RATE * seconds))

def render(part, pipeline, *, title: str, total: int, voice: str, preview: bool, speed: float, force: bool, max_chars: int = 280) -> None:
    output = part["audio"]
    if preview:
        output = output.with_name(output.stem + ".preview.mp3")
    dest_dir = output.parent
    dest_dir.mkdir(parents=True, exist_ok=True)
    if output.exists() and not force:
        print(f"Skip existing {output.name} (use --force to replace)")
        return
    text = part["text"].read_text(encoding="utf-8")
    if preview:
        # Short excerpt; do not change the stored source.
        text = text[:1300]
    work = tempfile.TemporaryDirectory(prefix=".audiobook-", dir=dest_dir)
    tmp_wav = Path(work.name) / "chapter.wav"
    tmp_mp3 = Path(work.name) / "chapter.mp3"
    import numpy as np
    try:
        with wave.open(str(tmp_wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            count = 0
            for chunk in segments(text, max_chars):
                # French uses eSpeak phonemization; one input must stay short.
                generated = 0
                for result in pipeline(chunk, voice=voice, speed=speed):
                    audio = result.audio
                    if audio is None:
                        raise RuntimeError(f"No generated sound in {part['id']} at chunk {count}")
                    if hasattr(audio, "detach"):
                        audio = audio.detach().cpu().numpy()
                    samples = np.asarray(audio, dtype=np.float32).reshape(-1)
                    if samples.size == 0 or not np.isfinite(samples).all():
                        raise RuntimeError("Empty TTS segment")
                    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
                    w.writeframes(pcm.tobytes())
                    append_silence(w, 0.16)
                    generated += 1
                if not generated:
                    raise RuntimeError("No sound returned for segmentation chunk")
                count += 1
                if count % 25 == 0:
                    print(f"  {part['id']}: {count} passages générés", flush=True)
                append_silence(w, 0.28)
            if count == 0:
                raise RuntimeError("No input segments to narrate")
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp_wav),
            "-vn", "-ac", "1", "-b:a", "64k",
            "-metadata", f"title={part['heading']}",
            "-metadata", f"album={title}",
            "-metadata", f"track={part['index']+1}/{total}",
            str(tmp_mp3)
        ], check=True)
        if not tmp_mp3.is_file() or tmp_mp3.stat().st_size < 1024:
            raise RuntimeError("FFmpeg produced no usable MP3")
        tmp_mp3.replace(output)
        print(f"OK {output.name} ({count} passages)")
    finally:
        tmp_wav.unlink(missing_ok=True)
        tmp_mp3.unlink(missing_ok=True)
        work.cleanup()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--chapter", help="Select manifest chapter id")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--lang-code", default="f")
    p.add_argument("--voice", default="ff_siwis")
    p.add_argument("--device", choices=["cpu", "cuda"])
    p.add_argument("--max-chars", type=int, default=280)
    p.add_argument("--force", action="store_true")
    args = p.parse_args(argv)
    if args.preview and args.all:
        p.error("--preview requires --chapter")
    if not 0.5 <= args.speed <= 2 or not 1 <= args.max_chars <= 280:
        p.error("Speed must be 0.5–2 and max-chars 1–280")
    if not shutil.which("ffmpeg"):
        p.error("FFmpeg not found")
    title, all_parts, protected = load_manifest(args.root, args.manifest)
    parts = all_parts if args.all else [part for part in all_parts if part["id"] == args.chapter]
    if not parts:
        p.error("Unknown chapter id")
    for part in parts:
        if not part["text"].is_file():
            p.error("Missing chapter text: " + part["id"])
        preview_output = part["audio"].with_name(part["audio"].stem + ".preview.mp3").resolve()
        if args.preview and preview_output in protected:
            p.error("Preview conflicts with manifest/source/output")
    # Require preinstalled cached model weights. No API invocation.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from kokoro import KPipeline
    pipeline = KPipeline(lang_code=args.lang_code, device=args.device)
    for part in parts:
        render(part, pipeline, title=title, total=len(all_parts), voice=args.voice,
               preview=args.preview, speed=args.speed, force=args.force, max_chars=args.max_chars)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

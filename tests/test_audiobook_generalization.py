"""Synthetic chapter copying, segmentation and M4B tests. No TTS model downloads."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from audiobook_common import load_manifest
from prepare_audiobook_chapters import split, main as prepare
from generate_audiobook_audio import segments, render
from assemble_audiobook_m4b import chapter_metadata, main as assemble


class AudiobookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = self.root / "manifest.json"
        self.parts = [{"id":"a","heading":"CHAPITRE 1 — A","text":"a.txt","audio":"a.mp3"},
                      {"id":"b","heading":"CHAPITRE 2 — B","text":"b.txt","audio":"b.mp3"}]
        self.manifest.write_text(json.dumps({"title":"Test","parts":self.parts}),encoding="utf-8")
        self.master = self.root / "master.txt"
        self.text = "CHAPITRE 1 — A\n\nUne phrase.\n\nCHAPITRE 2 — B\n\nUne autre phrase.\n"
        self.master.write_bytes(self.text.encode("utf-8"))
        self.args = ["--root",str(self.root),"--manifest",str(self.manifest)]

    def test_verbatim_split_and_check(self):
        self.assertEqual("".join(split(self.text,2)),self.text)
        self.assertEqual(prepare(self.args+["--source",str(self.master),"--check"]),1)
        self.assertEqual(prepare(self.args+["--source",str(self.master),"--write"]),0)
        self.assertEqual(prepare(self.args+["--source",str(self.master),"--check"]),0)
        self.assertEqual((self.root/"a.txt").read_bytes()+(self.root/"b.txt").read_bytes(),self.master.read_bytes())
        with self.assertRaises(ValueError):
            split("prefix\n"+self.text,2)

    def test_duplicate_and_outside_manifest(self):
        with self.assertRaises(ValueError):
            split(self.text,3)
        data = {"title":"Test","parts":[dict(self.parts[0],text="../a.txt")]}
        self.manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            load_manifest(self.root,self.manifest)

    def test_segment_and_metadata(self):
        text = "Un texte. Une suite de mots."
        chunks = list(segments(text,10))
        self.assertTrue(all(len(x)<=10 for x in chunks))
        self.assertEqual(" ".join(chunks),text)
        with self.assertRaises(ValueError):
            list(segments("longtoken",3))
        m = chapter_metadata("Test",self.parts,[1.25,2.0])
        self.assertIn("START=1250\nEND=3250",m)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and importlib.util.find_spec("numpy"), "Optional native audio dependencies")
    def test_synthetic_audio_and_m4b(self):
        import numpy as np
        self.assertEqual(prepare(self.args+["--source",str(self.master),"--write"]),0)
        title, parts, _ = load_manifest(self.root,self.manifest)
        def synthetic(chunk, voice, speed):
            yield SimpleNamespace(audio=np.sin(2*np.pi*440*np.arange(12000)/24000)*0.1)
        for part in parts:
            render(part, synthetic, title=title, total=2, voice="synthetic", preview=False, speed=1, force=False)
            self.assertTrue(part["audio"].is_file())
        output = self.root / "test.m4b"
        self.assertEqual(assemble(self.args+["--output",str(output)]),0)
        probe = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_chapters","-of","json",str(output)],text=True))
        self.assertEqual(len(probe["chapters"]),2)
        self.assertEqual(probe["chapters"][0]["tags"]["title"],self.parts[0]["heading"])


if __name__ == "__main__":
    unittest.main()

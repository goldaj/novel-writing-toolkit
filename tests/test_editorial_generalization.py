"""Synthetic tests for the existing editorial scripts' generalized interfaces."""
from __future__ import annotations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
import manuscript_metrics
import prose_style_metrics
import reflow_narrative_paragraphs as reflow
from prepare_manuscript_sections import prepare_configured
from final_manuscript_qa import configured_report


class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "sample.txt"
        self.path.write_text("CHAPITRE 1\n\nMira marche. Mira écoute.\n\nCHAPITRE 2\n\nLe pont est calme.\n", encoding="utf-8")

    def test_names_and_metrics(self):
        a = manuscript_metrics.analyze(self.path, ["Mira", "Noa"])
        self.assertEqual(a["name_counts"], {"Mira": 2, "Noa": 0})
        self.assertEqual(len(a["sections"]), 2)
        self.assertEqual(manuscript_metrics.analyze(self.path)["name_counts"], {})

    def test_tic_profile(self):
        a = prose_style_metrics.metrics(self.path, ["mira", "pont"])
        self.assertEqual(a["tics"]["mira"]["count"], 2)
        self.assertEqual(a["tics"]["pont"]["count"], 1)
        self.assertEqual(prose_style_metrics.metrics(self.path, [])["tics"], {})

    def test_preserve_and_reflow(self):
        source = "CHAPITRE 1\n\nElle marche.\n\nStop ici.\n\nElle revient.\n"
        self.assertIn("\n\nStop ici.\n\n", reflow.reflow(source, 8, 25, {"Stop ici."}))
        self.assertNotIn("\n\nStop ici.\n\n", reflow.reflow(source, 8, 25, set()))
        with self.assertRaises(ValueError):
            reflow.reflow(source, 25, 8)

    def test_configured_prepare(self):
        specs = [{"file":"one.txt","start":"CHAPITRE 1","end":"CHAPITRE 2"},
                 {"file":"two.txt","start":"CHAPITRE 2","end":None,"replace_heading":"Partie 2"}]
        out = self.root / "out"
        original = self.path.read_bytes()
        prepare_configured(self.path, out, specs)
        self.assertTrue((out / "two.txt").read_text().startswith("Partie 2"))
        self.assertEqual(self.path.read_bytes(), original)
        with self.assertRaises(FileExistsError):
            prepare_configured(self.path, out, specs)

    def test_qa_heading_line_endings_preserve_source(self):
        import hashlib
        profile = {"headings": ["CHAPITRE 1", "CHAPITRE 2"],
                   "heading_pattern": r"^CHAPITRE \d+$"}
        for newline in (b"\n", b"\r\n"):
            with self.subTest(newline=newline):
                raw = newline.join([b"CHAPITRE 1", b"Texte.", b"CHAPITRE 2", b"Suite."])
                self.path.write_bytes(raw)
                report = configured_report(self.path, profile)
                self.assertTrue(report["passed"], report)
                self.assertEqual(report["bytes"], len(raw))
                self.assertEqual(report["sha256"].lower(), hashlib.sha256(raw).hexdigest())
                self.assertEqual(self.path.read_bytes(), raw)
                self.path.write_bytes(raw.replace(b"CHAPITRE 1", b"CHAPITRE 3"))
                self.assertFalse(configured_report(self.path, profile)["passed"])

    def test_qa_profile(self):
        profile = {"headings":["CHAPITRE 1","CHAPITRE 2"],
                   "heading_pattern":r"^CHAPITRE \d+$", "minimum_words":2,
                   "required_phrases":["Mira"], "forbidden_phrases":["inconnu"]}
        report = configured_report(self.path, profile)
        self.assertTrue(report["passed"], report)
        profile["forbidden_phrases"] = ["pont"]
        self.assertFalse(configured_report(self.path, profile)["passed"])

    def test_assembly_discover_refuses_overwrite(self):
        draft = self.root / "draft"
        draft.mkdir()
        (draft / "chapter_01.txt").write_text("CHAPITRE 1\n\nTest.\n", encoding="utf-8")
        output = self.root / "out.txt"
        output.write_text("existing", encoding="utf-8")
        p = subprocess.run([sys.executable, str(TOOLS / "assemble_manuscript.py"), "--discover",
                            "--draft-dir", str(draft), "--output", str(output),
                            "--manifest", str(self.root / "manifest.txt")], capture_output=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(output.read_text(), "existing")


if __name__ == "__main__":
    unittest.main()

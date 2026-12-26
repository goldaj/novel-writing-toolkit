"""Synthetic optional dependency tests for DOCX extraction and PDF page QA."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))


class OptionalTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("docx"), "Optional python-docx")
    def test_docx_batch(self):
        from docx import Document
        from extract_docx_corpus import extract_docx
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input"
            source.mkdir()
            doc = Document()
            doc.add_paragraph("Texte synthétique")
            doc.add_table(rows=1,cols=1).cell(0,0).text = "Cellule"
            original = source / "fixture.docx"
            doc.save(original)
            self.assertIn("Cellule",extract_docx(original))
            out = root / "out"
            cmd = [sys.executable,str(TOOLS/"extract_docx_corpus.py"),str(source),str(out)]
            subprocess.run(cmd,check=True)
            self.assertIn("Texte synthétique",(out/"fixture.txt").read_text(encoding="utf-8"))
            self.assertEqual(len(json.loads((out/"_manifest.json").read_text())),1)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)

    @unittest.skipUnless(importlib.util.find_spec("pypdfium2") and importlib.util.find_spec("PIL"), "Optional PDF dependencies")
    def test_pdf_page_and_spread(self):
        from PIL import Image
        from render_pdf import render
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            pdf = root / "fixture.pdf"
            image = Image.new("RGB",(100,150),"blue")
            image.save(pdf,save_all=True,append_images=[Image.new("RGB",(100,150),"green")])
            out = root / "qa"
            render(pdf,out,1.0,[(1,2,"Test")])
            self.assertEqual(len(list((out/"pages").glob("*.png"))),2)
            self.assertEqual(len(list((out/"spreads").glob("*.png"))),1)
            self.assertEqual(len(list((out/"contacts").glob("*.jpg"))),1)
            with self.assertRaises(ValueError):
                render(pdf,root/"bad",1.0,[(1,3,"Missing")])
            with self.assertRaises(ValueError):
                render(pdf,out,1.0,[])

    @unittest.skipUnless(importlib.util.find_spec("pypdfium2") and importlib.util.find_spec("PIL"), "Optional PDF dependencies")
    def test_pdf_released_after_invalid_pair(self):
        from unittest.mock import patch
        from render_pdf import render
        with tempfile.TemporaryDirectory() as folder, patch("render_pdf.pdfium.PdfDocument") as pdf:
            pdf.return_value.__len__.return_value = 2
            root = Path(folder)
            with self.assertRaises(ValueError):
                render(root / "test.pdf", root / "bad", 1.0, [(1, 3, "Missing")])
            pdf.return_value.close.assert_called_once_with()
            self.assertFalse((root / "bad").exists())


if __name__ == "__main__":
    unittest.main()

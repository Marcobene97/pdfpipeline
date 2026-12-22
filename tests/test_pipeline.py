import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pdfpipeline.pdftext import have_pdftotext, pdf_to_text
from pdfpipeline.tables import dedupe_headers, extract_rows, is_rule, split_row, write_csv


SAMPLE_TEXT = """\
Name        Qty    Price
-----------------------
Widget       4     9.99
Gadget       2    19.50

SingleWordLine
"""


class TestTableParser(unittest.TestCase):
    def test_split_row(self):
        self.assertEqual(split_row("Widget       4     9.99"), ["Widget", "4", "9.99"])

    def test_rule_detected(self):
        self.assertTrue(is_rule("-------"))
        self.assertFalse(is_rule("Widget 4"))

    def test_extract_rows_drops_rules_and_singles(self):
        rows = extract_rows(SAMPLE_TEXT)
        self.assertEqual(rows, [
            ["Name", "Qty", "Price"],
            ["Widget", "4", "9.99"],
            ["Gadget", "2", "19.50"],
        ])

    def test_keep_singles(self):
        rows = extract_rows(SAMPLE_TEXT, keep_singles=True)
        self.assertIn(["SingleWordLine"], rows)

    def test_dedupe_headers(self):
        rows = [["A", "B"], ["A", "B"], ["1", "2"]]
        self.assertEqual(dedupe_headers(rows), [["A", "B"], ["1", "2"]])

    def test_write_csv(self):
        out = ROOT / "tests" / "_tmp.csv"
        write_csv([["a", "b"], ["1", "2"]], out)
        self.assertEqual(out.read_text().splitlines()[0], "a,b")
        out.unlink()


@unittest.skipUnless(have_pdftotext(), "pdftotext not installed")
class TestEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pdf = ROOT / "tests" / "fixtures" / "sample.pdf"
        if not cls.pdf.exists():
            subprocess.run([sys.executable, str(ROOT / "tools" / "make_sample_pdf.py"), str(cls.pdf)], check=True)

    def test_pdf_to_text_and_tables(self):
        txt = pdf_to_text(self.pdf, layout=True)
        self.assertIn("Widget", txt)
        rows = extract_rows(txt)
        self.assertTrue(any("Widget" in r[0] for r in rows if r))

    def test_cli_run(self):
        outdir = ROOT / "tests" / "_out"
        p = subprocess.run([sys.executable, "-m", "pdfpipeline", "run", str(self.pdf),
                            "--outdir", str(outdir)], cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue((outdir / "text.txt").exists())
        self.assertTrue((outdir / "tables.csv").exists())
        self.assertIn("Widget", (outdir / "text.txt").read_text())


if __name__ == "__main__":
    unittest.main()

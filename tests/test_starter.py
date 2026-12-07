import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from csv_audit import audit, formula_risk, read_records, validate_quotes
from md_to_deck import parse_outline, render_deck


class DeckTests(unittest.TestCase):
    def test_sample(self):
        slides = parse_outline((ROOT / "samples/launch.md").read_text(encoding="utf-8"))
        self.assertEqual(len(slides), 2)
        self.assertIn("aspect-ratio: 16 / 9", render_deck(slides))

    def test_html_escaping(self):
        html = render_deck(parse_outline('# A & B\n- <script>"unsafe"</script>'))
        self.assertIn("A &amp; B", html)
        self.assertIn("&lt;script&gt;&quot;unsafe&quot;&lt;/script&gt;", html)
        self.assertNotIn("<script>", html)

    def test_invalid_outline(self):
        for text in ("", "- orphan", "# Title\n---", "# Title\n# Another", "# Title\nraw text"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_outline(text)


class CsvTests(unittest.TestCase):
    def test_sample_findings(self):
        records = read_records(ROOT / "samples/tasks.csv")
        self.assertEqual(audit(records, has_header=True), ([(3, 2)], [(4, 2)]))

    def test_rfc_quoting(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "quoted.csv"
            path.write_bytes(b'a,"b,b",c\r\na,"a""b\r\nc",d\r\n')
            self.assertEqual(read_records(path), [["a", "b,b", "c"], ["a", 'a"b\r\nc', "d"]])

    def test_malformed_quotes(self):
        for text in ('a,b"c\n', 'a,"b" trailing\r\n', 'a,"unclosed', "a\rb"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_quotes(text)

    def test_inconsistent_width(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "wrong.csv"
            path.write_bytes(b"a,b\r\njust one\r\n")
            with self.assertRaisesRegex(ValueError, "record 2"):
                read_records(path)

    def test_single_column_empty_record(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "empty-cell.csv"
            path.write_bytes(b"Field\r\n\r\nvalue\r\n")
            self.assertEqual(read_records(path), [["Field"], [""], ["value"]])

    def test_formula_prefixes(self):
        for cell in ("=1+2", "  +1", "-1", "@sum", "\ttext", "\rtext", "\ntext", "\uff1d1"):
            with self.subTest(cell=cell):
                self.assertTrue(formula_risk(cell))
        self.assertFalse(formula_risk("ordinary = content"))

    def test_neutralized_copy(self):
        with tempfile.TemporaryDirectory() as work:
            out = Path(work) / "clean.csv"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/csv_audit.py"), str(ROOT / "samples/tasks.csv"),
                 "--header", "--safe-output", str(out)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            with out.open(newline="", encoding="utf-8") as handle:
                self.assertEqual(list(csv.reader(handle))[-1], ["Finance", "'=1+2"])

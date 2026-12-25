import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from orgweaver.cli import main


class TestCli(unittest.TestCase):
    def sample_file(self, text="* Hello\n** TODO World\n"):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        p = Path(td.name) / "notes.org"
        p.write_text(text, encoding="utf-8")
        return p

    def run_main(self, argv, stdin_text=""):
        out = io.StringIO()
        with patch("sys.stdin", io.StringIO(stdin_text)), patch("sys.stdout", out), \
                patch("sys.stderr", io.StringIO()):
            code = main(argv)
        return code, out.getvalue()

    def test_convert_md_stdout(self):
        p = self.sample_file()
        code, out = self.run_main(["convert", str(p)])
        self.assertEqual(code, 0)
        self.assertIn("# Hello", out)
        self.assertIn("## [TODO] World", out)

    def test_convert_mermaid(self):
        p = self.sample_file()
        code, out = self.run_main(["convert", str(p), "--to", "mermaid"])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("mindmap"))

    def test_convert_html_to_file(self):
        p = self.sample_file()
        out_file = Path(p).with_suffix(".html")
        code, _ = self.run_main(["convert", str(p), "--to", "html", "--out", str(out_file)])
        self.assertEqual(code, 0)
        self.assertTrue(out_file.exists())
        self.assertIn("Hello", out_file.read_text(encoding="utf-8"))

    def test_convert_stdin(self):
        code, out = self.run_main(["convert", "-"], stdin_text="* Via stdin\n")
        self.assertEqual(code, 0)
        self.assertIn("# Via stdin", out)

    def test_missing_file(self):
        code, _ = self.run_main(["convert", "nope-missing.org"])
        self.assertEqual(code, 1)

    def test_demo(self):
        code, out = self.run_main(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("DEMO PASS", out)
        self.assertIn("mindmap", out)


if __name__ == "__main__":
    unittest.main()

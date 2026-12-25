import unittest

from orgweaver import parse_org, to_html, to_markdown, to_mermaid

SAMPLE = """* Project Atlas
** TODO Write launch post :writing:
Draft the announcement.
** DONE [#A] Book venue
** NEXT Ship demo build
*** TODO Record walkthrough
* Personal
** WAITING Renew passport :admin:
"""


class TestParse(unittest.TestCase):
    def test_levels_and_titles(self):
        root = parse_org(SAMPLE)
        self.assertEqual(len(root.children), 2)
        atlas = root.children[0]
        self.assertEqual(atlas.title, "Project Atlas")
        self.assertEqual(len(atlas.children), 3)
        ship = atlas.children[2]
        self.assertEqual(ship.children[0].title, "Record walkthrough")
        self.assertEqual(ship.children[0].level, 3)

    def test_keyword_and_priority_and_tags(self):
        root = parse_org(SAMPLE)
        todo = root.children[0].children[0]
        self.assertEqual(todo.keyword, "TODO")
        self.assertEqual(todo.tags, ["writing"])
        done = root.children[0].children[1]
        self.assertEqual(done.keyword, "DONE")
        self.assertEqual(done.priority, "A")
        self.assertEqual(done.title, "Book venue")

    def test_body_kept(self):
        root = parse_org(SAMPLE)
        self.assertIn("Draft the announcement.", root.children[0].children[0].body)

    def test_empty_input(self):
        root = parse_org("")
        self.assertEqual(root.children, [])
        self.assertIn("empty", to_mermaid(root))

    def test_plain_text_only(self):
        root = parse_org("just some notes\nmore notes\n")
        self.assertEqual(root.children, [])
        self.assertIn("just some notes", to_markdown(root))

    def test_deep_nesting(self):
        root = parse_org("* A\n** B\n*** C\n**** D\n** B2\n* Z\n")
        self.assertEqual([c.title for c in root.children], ["A", "Z"])
        b = root.children[0].children[0]
        d = b.children[0].children[0]
        self.assertEqual(d.title, "D")
        self.assertEqual([c.title for c in root.children[0].children], ["B", "B2"])


class TestRender(unittest.TestCase):
    def test_markdown_headings(self):
        md = to_markdown(parse_org(SAMPLE))
        self.assertIn("# Project Atlas", md)
        self.assertIn("## [TODO] Write launch post :writing:", md)
        self.assertIn("### [TODO] Record walkthrough", md)
        self.assertIn("Draft the announcement.", md)

    def test_mermaid_shape(self):
        mm = to_mermaid(parse_org(SAMPLE))
        lines = mm.splitlines()
        self.assertEqual(lines[0], "mindmap")
        self.assertTrue(any("root((" in ln for ln in lines))
        self.assertTrue(any("TODO" in ln for ln in lines))

    def test_mermaid_escapes(self):
        mm = to_mermaid(parse_org('* Title (with parens); semi\n'))
        # parens/semicolons must not break mermaid syntax
        self.assertNotIn(";", mm.splitlines()[2] if len(mm.splitlines()) > 2 else "")

    def test_html_escapes(self):
        out = to_html(parse_org("* <script>alert(1)</script>\n"))
        self.assertIn("&lt;script&gt;", out)
        self.assertNotIn("<script>alert", out)
        self.assertIn("<!doctype html>", out)


if __name__ == "__main__":
    unittest.main()

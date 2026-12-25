"""Command-line interface for OrgWeaver."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .convert import parse_org, to_html, to_markdown, to_mermaid

SAMPLE = """* Project Atlas
** TODO Write launch post :writing:
Draft the announcement before Friday.
** DONE [#A] Book venue
** NEXT Ship demo build
*** TODO Record walkthrough video
* Personal
** WAITING Renew passport :admin:
"""


def _count_nodes(root) -> int:
    n = 0
    stack = [root]
    while stack:
        node = stack.pop()
        if node.level > 0:
            n += 1
        stack.extend(node.children)
    return n


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="orgweaver",
        description="Convert Org-mode outlines to Markdown, Mermaid mindmaps, or HTML.")
    parser.add_argument("--version", action="version", version=f"orgweaver {__version__}")
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("convert", help="convert an .org file (or stdin with -)")
    p.add_argument("input")
    p.add_argument("--to", choices=["md", "mermaid", "html"], default="md")
    p.add_argument("--out", default=None, help="output file (default: stdout)")

    p_demo = sub.add_parser("demo")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 2

    if args.cmd == "demo":
        root = parse_org(SAMPLE)
        print(f"parsed {_count_nodes(root)} nodes from the sample outline")
        print("--- markdown ---")
        print(to_markdown(root), end="")
        print("--- mermaid ---")
        print(to_mermaid(root), end="")
        print("DEMO PASS")
        return 0

    if args.cmd == "convert":
        if args.input == "-":
            text = sys.stdin.read()
            source = "<stdin>"
        else:
            pth = Path(args.input)
            if not pth.exists():
                print(f"error: no such file: {pth}", file=sys.stderr)
                return 1
            text = pth.read_text(encoding="utf-8")
            source = str(pth)
        root = parse_org(text)
        rendered = {"md": to_markdown, "mermaid": to_mermaid, "html": to_html}[args.to](root)
        if args.out:
            Path(args.out).write_text(rendered, encoding="utf-8")
            print(f"wrote {args.out} ({_count_nodes(root)} nodes from {source})", file=sys.stderr)
        else:
            sys.stdout.write(rendered)
            if not rendered.endswith("\n"):
                sys.stdout.write("\n")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())

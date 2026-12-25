"""Renderers: Org outline -> Markdown / Mermaid mindmap / HTML.

Input grammar (a pragmatic Org subset):
  * HEADING ROLE ...   one or more '*' then space then title
  * TODO|DONE|NEXT Title   optional keyword after stars
  PRIO_A / [#A] priority tags are parsed and rendered as badges
  :tags: at end of heading line (org-style :tag1:tag2:) become chips
Rest is treated as body text (kept verbatim).
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field

HEADING_RE = re.compile(r"^(\*+)\s+(.*\S)\s*$")
TODO_KEYWORDS = {"TODO", "DONE", "NEXT", "WAITING", "CANCELLED", "IN-PROGRESS"}
PRIO_RE = re.compile(r"(?:PRIO_([A-Z])|\[#([A-Z])\])")
TAG_RE = re.compile(r"((?::[A-Za-z0-9_@#%]+)+:)\s*$")


@dataclass
class Node:
    level: int
    title: str
    keyword: str | None = None
    priority: str | None = None
    tags: list = field(default_factory=list)
    body: list = field(default_factory=list)
    children: list = field(default_factory=list)


def parse_org(text: str) -> Node:
    root = Node(level=0, title="")
    stack: list[Node] = [root]
    for raw in text.splitlines():
        hm = HEADING_RE.match(raw)
        if hm:
            stars, rest = hm.group(1), hm.group(2).strip()
            level = len(stars)
            keyword = None
            priority = None
            tags: list[str] = []
            tm = TAG_RE.search(rest)
            if tm:
                tags = [t for t in tm.group(1).split(":") if t]
                rest = rest[: tm.start()].strip()
            pm = PRIO_RE.search(rest)
            if pm:
                priority = pm.group(1) or pm.group(2)
                rest = (rest[: pm.start()] + rest[pm.end():]).strip()
            parts = rest.split(None, 1)
            if parts and parts[0].upper() in TODO_KEYWORDS:
                keyword = parts[0].upper()
                rest = parts[1] if len(parts) > 1 else ""
            node = Node(level=level, title=rest.strip() or "(untitled)",
                        keyword=keyword, priority=priority, tags=tags)
            while stack and stack[-1].level >= level:
                stack.pop()
            stack[-1].children.append(node)
            stack.append(node)
        else:
            stack[-1].body.append(raw)
    return root


def _label(node: Node) -> str:
    bits = []
    if node.keyword:
        bits.append(f"[{node.keyword}]")
    if node.priority:
        bits.append(f"P{node.priority}")
    bits.append(node.title)
    if node.tags:
        bits.append(" ".join(f":{t}:" for t in node.tags))
    return " ".join(bits)


def to_markdown(root: Node) -> str:
    out: list[str] = []

    def walk(node: Node, depth: int) -> None:
        for child in node.children:
            out.append("#" * min(6, child.level) + " " + _label(child))
            out.append("")
            for b in child.body:
                out.append(b)
            if any(b.strip() for b in child.body):
                out.append("")
            walk(child, depth + 1)

    pre = [b for b in root.body if b.strip()]
    out.extend(pre)
    if pre:
        out.append("")
    walk(root, 1)
    return "\n".join(out).rstrip() + "\n"


def to_mermaid(root: Node) -> str:
    lines = ["mindmap"]

    def esc(s: str) -> str:
        return s.replace('"', "'").replace("(", "[").replace(")", "]").replace(";", ",").strip()

    def walk(node: Node, depth: int) -> None:
        for child in node.children:
            indent = "  " * depth
            lines.append(f"{indent}{esc(_label(child))}")
            walk(child, depth + 1)

    if root.children:
        first = root.children[0] if len(root.children) == 1 and not root.body else None
        if first is not None and not first.children:
            lines.append(f"  root(({esc(_label(first))}))")
        else:
            for child in root.children:
                lines.append(f"  root(({esc(_label(child))}))")
                walk(child, 2)
    else:
        lines.append("  root((empty))")
    return "\n".join(lines) + "\n"


def to_html(root: Node) -> str:
    def render_node(node: Node) -> str:
        inner = [f"<h{min(6, node.level)}>{html.escape(_label(node))}</h{min(6, node.level)}>"]
        body = "\n".join(b for b in node.body if b.strip())
        if body:
            inner.append(f"<p>{html.escape(body).replace(chr(10), '<br>')}</p>")
        for c in node.children:
            inner.append(render_node(c))
        tag = "section" if node.level > 0 else "div"
        return f"<{tag}>\n" + "\n".join(inner) + f"\n</{tag}>"

    pre = "\n".join(b for b in root.body if b.strip())
    head = "<h1>OrgWeaver</h1>\n" + (f"<p>{html.escape(pre)}</p>\n" if pre else "")
    return (
        "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>OrgWeaver</title><style>body{font-family:system-ui,sans-serif;"
        "margin:2rem;line-height:1.5}section{margin-left:1.2rem}</style></head><body>\n"
        + head + render_node(root) + "\n</body></html>\n"
    )

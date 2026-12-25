# OrgWeaver

**Your Org outlines, everywhere.**

OrgWeaver converts Org-mode outline files into clean Markdown,
Mermaid mindmaps (paste into GitHub/Notion/docs and it renders), or
standalone HTML — preserving TODO keywords, priorities, and tags as
readable badges. Zero dependencies, pure Python standard library.

## Quick start

```bash
pip install .
orgweaver convert project.org                     # -> Markdown on stdout
orgweaver convert project.org --to mermaid        # -> mindmap
orgweaver convert project.org --to html --out project.html
orgweaver demo                                    # tour on a sample outline
```

Without installing (from a clone): `PYTHONPATH=src python -m orgweaver demo`

## Example

Input (`examples/project.org`):

```org
* Project Atlas
** TODO Write launch post :writing:
Draft the announcement before Friday.
** DONE [#A] Book venue
** NEXT Ship demo build
*** TODO Record walkthrough video
```

Markdown output:

```markdown
# Project Atlas

## [TODO] Write launch post :writing:

Draft the announcement before Friday.

## [DONE] PA Book venue

## [NEXT] Ship demo build

### [TODO] Record walkthrough video
```

Mermaid output (renders as a mindmap on GitHub):

```mermaid
mindmap
  root((Project Atlas))
    [TODO] Write launch post :writing:
    [DONE] PA Book venue
    [NEXT] Ship demo build
      [TODO] Record walkthrough video
```

## Supported Org syntax

- Headings: one or more `*` + space + title (any depth)
- TODO keywords: `TODO DONE NEXT WAITING CANCELLED IN-PROGRESS`
- Priorities: `PRIO_A` or `[#A]` → rendered `PA`
- Tags: trailing `:tag1:tag2:` → rendered `:tag1:tag2:`
- Body text under a heading is carried through verbatim

## Python API

```python
from orgweaver import parse_org, to_markdown, to_mermaid, to_html

root = parse_org(open("project.org").read())
md = to_markdown(root)
mm = to_mermaid(root)
page = to_html(root)
```

## Honest limits

- This is a pragmatic outline converter, not an Org exporter engine:
  no tables, source blocks, drawers, timestamps, or `#+OPTIONS`
  handling — body text passes through untouched.
- Mermaid mindmap node text is sanitized (parens/brackets/semicolons)
  so output stays valid; very long titles will still be long.
- HTML output is a single self-contained file with minimal CSS —
  deliberately plain, easy to restyle.

## Layout

```
src/orgweaver/
  convert.py   # parser + Markdown/Mermaid/HTML renderers
  cli.py       # argparse CLI
examples/      # sample .org outline
tests/         # parser/renderer/CLI suites (unittest)
```

MIT licensed. No dependencies, no telemetry.

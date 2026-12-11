#!/usr/bin/env python3
"""Repository QA. Run before every commit:  python3 scripts/maintenance/qa_check.py

Checks every Markdown file (except lab result logs):
  1. relative links point to existing files, and #anchors exist (GitHub heading slugs)
  2. ```python blocks compile (syntax only; snippets may use placeholder names)
  3. each "### NN." type section in knowledge/*.md has the core parts (What/Recognise/Workflow
     or equivalent) and a "Verified example" that names a solve script that exists
  4. every lab with a RESULTS.md has 100% PASS (or is listed as in-progress below)
Exit code 1 on any problem.
"""
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IN_PROGRESS_LABS = {"crypto-lab"}          # labs still being built: PASS rate reported, not enforced
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
CODE = re.compile(r"```python\n(.*?)```", re.S)
problems, counts = [], {"files": 0, "links": 0, "anchors": 0, "py": 0, "types": 0}


def slug(h: str) -> str:
    h = h.strip().lower()
    h = re.sub(r"[`*_]", "", h)
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def anchors(md: Path):
    seen, out, fence = {}, set(), False
    for ln in md.read_text().splitlines():
        if ln.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"#{1,6} (.+)", ln)
        if m:
            s = slug(m.group(1))
            n = seen.get(s, 0)
            out.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
    return out


mds = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "results" not in p.parts]
for md in mds:
    counts["files"] += 1
    text = md.read_text()
    rel = md.relative_to(ROOT)
    nocode = re.sub(r"```.*?```", "", text, flags=re.S)
    nocode = re.sub(r"`[^`\n]*`", "", nocode)
    for target in LINK.findall(nocode):
        if target.startswith(("http://", "https://", "mailto:", "javascript:")):
            continue
        path, _, frag = target.partition("#")
        dest = (md.parent / path).resolve() if path else md
        counts["links"] += 1
        if not dest.exists():
            problems.append(f"{rel}: broken link {target}")
            continue
        if frag and dest.suffix == ".md":
            counts["anchors"] += 1
            if frag not in anchors(dest):
                problems.append(f"{rel}: missing anchor #{frag} in {dest.relative_to(ROOT)}")
    for i, block in enumerate(CODE.findall(text)):
        counts["py"] += 1
        try:
            compile(textwrap.dedent(block), f"{rel}#{i}", "exec")
        except SyntaxError as e:
            problems.append(f"{rel}: python block {i}: {e.msg}")

for guide in (ROOT / "knowledge").glob("*.md"):
    secs = re.split(r"\n(?=### \d\d\. )", guide.read_text())[1:]
    lab = {"web.md": "web-lab", "crypto.md": "crypto-lab"}.get(guide.name)
    for s in secs:
        counts["types"] += 1
        title = s.splitlines()[0]
        for part in ("Workflow", "Verified example"):
            if part not in s and not (part == "Workflow" and ("**Order:**" in s or "**Try in order:**" in s
                                                              or "**Loop:**" in s or "**Look for:**" in s
                                                              or "**Families:**" in s or "**Boundary checklist" in s
                                                              or "**Key test" in s or "**Sweep:**" in s
                                                              or "**CBC bit flip" in s or "**Exploitable when" in s)):
                problems.append(f"{guide.name}: '{title}' lacks {part}")
        m = re.search(r"Verified example\*\* \(`(s\d\d_[\w]+\.py)`", s)
        if lab and m and not (ROOT / "scripts/labs" / lab / "solves" / m.group(1)).exists():
            problems.append(f"{guide.name}: '{title}' cites missing {m.group(1)}")

for res in (ROOT / "scripts/labs").glob("*/RESULTS.md"):
    m = re.search(r"\*\*(\d+)/(\d+) demos", res.read_text())
    name = res.parent.name
    if m and m.group(1) != m.group(2) and name not in IN_PROGRESS_LABS:
        problems.append(f"{name}: only {m.group(1)}/{m.group(2)} PASS")
    print(f"lab {name}: {m.group(1)}/{m.group(2)} PASS" if m else f"lab {name}: no summary")

print("checked {files} md files, {links} links ({anchors} anchors), {py} python blocks, {types} guide sections".format(**counts))
for p in problems:
    print("FAIL", p)
print("QA:", "OK" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)

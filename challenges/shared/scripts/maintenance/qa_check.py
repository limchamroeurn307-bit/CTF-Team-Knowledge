#!/usr/bin/env python3
"""Repository QA. Run before every commit:  python3 challenges/shared/scripts/maintenance/qa_check.py

Checks every Markdown file (except lab result logs):
  1. relative links point to existing files, and #anchors exist (GitHub heading slugs)
  2. ```python blocks compile (syntax only; snippets may use placeholder names)
  3. layout: challenges/<category>/{challenge-types,tools,scripts}; every type folder has a README.md
     guide with the required sections in order; every challenge folder has a writeup.md
  4. worked examples (Python and Kali terminal solves) are identical to the lab code and recorded output
     (sync_demos.py --check), and every lab-backed guide has a Kali terminal solution
  5. every lab with a RESULTS.md has 100% PASS (or is listed as in-progress below)
Exit code 1 on any problem.
"""
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]  # repo root
IN_PROGRESS_LABS = set()   # e.g. {"cryptography lab"} while a lab is still being built          # labs still being built: PASS rate reported, not enforced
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


mds = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "results" not in p.parts and "dist" not in p.parts]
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

REQUIRED = ["## Overview", "## Recognition", "## Prerequisites", "## Tools", "## Solving workflow",
            "## Worked example", "## Troubleshooting and advanced approaches", "## Quick reference"]
CATEGORIES = {"osint", "digital-forensics", "web", "cryptography", "reverse-engineering", "pwn", "misc", "shared"}
for cat in (ROOT / "challenges").iterdir():
    if not cat.is_dir():
        problems.append(f"unexpected file challenges/{cat.name}")
        continue
    if cat.name not in CATEGORIES:
        problems.append(f"unknown category folder challenges/{cat.name}")
    if cat.name != "shared":
        extra = {p.name for p in cat.iterdir()} - {"challenge-types", "tools", "scripts"}
        if extra:
            problems.append(f"challenges/{cat.name}: unexpected {sorted(extra)} (allowed: challenge-types, tools, scripts)")
    for tdir in (cat / "challenge-types").glob("*") if (cat / "challenge-types").exists() else []:
        guide = tdir / "README.md"
        rel = guide.relative_to(ROOT)
        if not guide.exists():
            problems.append(f"{tdir.relative_to(ROOT)}: missing README.md type guide")
            continue
        counts["types"] += 1
        text = guide.read_text()
        heads = [h for h in REQUIRED if not re.search("^" + re.escape(h), text, re.M)]
        if heads:
            problems.append(f"{rel}: missing sections {heads}")
        if "<!-- BEGIN demo-output" in text and "<!-- BEGIN demo-kali " not in text:
            problems.append(f"{rel}: lab-backed worked example without a Kali terminal solution")
        pos = [text.find("\n" + h) for h in REQUIRED if h not in heads]
        if pos != sorted(pos):
            problems.append(f"{rel}: sections out of order")
        for ch in tdir.iterdir():
            if ch.is_dir() and not (ch / "writeup.md").exists():
                problems.append(f"{ch.relative_to(ROOT)}: challenge folder without writeup.md")
            if ch.is_dir() and ch.name != ch.name.lower():
                problems.append(f"{ch.relative_to(ROOT)}: folder names must be lowercase")

import subprocess
r = subprocess.run([sys.executable, str(ROOT / "challenges/shared/scripts/maintenance/sync_demos.py"), "--check"],
                   capture_output=True, text=True)
if r.returncode:
    problems.append("worked examples differ from lab code/output: run sync_demos.py\n" + r.stdout)

for res in (ROOT / "challenges").glob("*/scripts/lab/RESULTS.md"):
    m = re.search(r"\*\*(\d+)/(\d+) demos", res.read_text())
    name = res.parents[2].name + " lab"
    if m and m.group(1) != m.group(2) and name not in IN_PROGRESS_LABS:
        problems.append(f"{name}: only {m.group(1)}/{m.group(2)} PASS")
    k = re.search(r"\*\*(\d+)/(\d+) terminal solves", res.read_text())
    if k and k.group(1) != k.group(2) and name not in IN_PROGRESS_LABS:
        problems.append(f"{name}: only {k.group(1)}/{k.group(2)} Kali terminal solves PASS")
    print(f"lab {name}: {m.group(1)}/{m.group(2)} PASS" + (f", kali {k.group(1)}/{k.group(2)}" if k else "") if m else f"lab {name}: no summary")

print("checked {files} md files, {links} links ({anchors} anchors), {py} python blocks, {types} type guides".format(**counts))
for p in problems:
    print("FAIL", p)
print("QA:", "OK" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)

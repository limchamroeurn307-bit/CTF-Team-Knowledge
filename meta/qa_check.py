#!/usr/bin/env python3
"""Quality checks for the knowledge base. Run before every commit.

    python3 meta/qa_check.py

Checks:
  1. every ```python block in KNOWLEDGE/ compiles (syntax only; snippets with
     placeholders such as BASE/URL are allowed to reference undefined names)
  2. every relative Markdown link points to an existing file
  3. every numbered chapter has sections A..J in order
  4. every demo/lab-source marker pair has been filled by sync_demos.py
  5. every chapter that claims "verified" has a PASS row in LAB/web-lab/RESULTS.md
Exit code 1 if anything fails.
"""
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "KNOWLEDGE"
problems: list[str] = []

CODE = re.compile(r"```python\n(.*?)```", re.S)
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
MARK = re.compile(r"<!-- BEGIN (demo-code|demo-output|lab-source) (\S+) -->(.*?)<!-- END \1 \2 -->", re.S)
SECTIONS = [f"## {c}." for c in "ABCDEFGHIJ"]

results = (ROOT / "LAB/web-lab/RESULTS.md")
passed = set(re.findall(r"\| (\d\d) \| `solves/[^`]+` \| PASS", results.read_text())) if results.exists() else set()

n_code = n_links = n_chapters = 0
for md in sorted(KB.rglob("*.md")):
    text = md.read_text()
    rel = md.relative_to(ROOT)
    for i, block in enumerate(CODE.findall(text)):
        n_code += 1
        try:
            compile(textwrap.dedent(block), f"{rel}#py{i}", "exec")   # blocks inside list items are indented
        except SyntaxError as e:
            problems.append(f"{rel}: python block {i} syntax error: {e.msg} (line {e.lineno})")
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "javascript:")):
            continue
        n_links += 1
        if not (md.parent / target).resolve().exists():
            problems.append(f"{rel}: broken link -> {target}")
    # A-J structure is required for challenge-type chapters; Shared-Fundamentals 02/03 are guides
    is_guide = md.parent.name == "Shared-Fundamentals" and not md.name.startswith("01-")
    if re.match(r"\d\d-", md.name) and md.name != "00-web-toolbox.md" and not is_guide:
        n_chapters += 1
        pos = [text.find(s) for s in SECTIONS]
        if -1 in pos or pos != sorted(pos):
            missing = [s for s, p in zip(SECTIONS, pos) if p == -1]
            problems.append(f"{rel}: sections missing/out of order {missing or 'order'}")
        for kind, ref, body in MARK.findall(text):
            if "```" not in body:
                problems.append(f"{rel}: marker {kind} {ref} not synced")
        m = re.search(r"Lab demo:\*\* `solves/s(\d\d)_", text)
        if m and "verified" in text.split("\n", 3)[2] and m.group(1) not in passed:
            problems.append(f"{rel}: claims verified but s{m.group(1)} not PASS in RESULTS.md")

print(f"checked {n_chapters} chapters, {n_code} python blocks, {n_links} relative links")
for p in problems:
    print("FAIL", p)
print("QA:", "OK" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)

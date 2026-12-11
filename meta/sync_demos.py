#!/usr/bin/env python3
"""Copy verified lab code and output into the knowledge chapters, so the chapters can never
drift from what was actually executed.

In a chapter, write:
    <!-- BEGIN demo-code s08 -->
    <!-- END demo-code s08 -->
    <!-- BEGIN demo-output s08 -->
    <!-- END demo-output s08 -->
    <!-- BEGIN lab-source routes/injection.py:sqli_products -->
    <!-- END lab-source routes/injection.py:sqli_products -->

and run:  python3 meta/sync_demos.py
Everything between each BEGIN/END pair is replaced with the current file contents.
'lab-source FILE:FUNC' inlines one function (plus decorators) from the lab source.
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "LAB" / "web-lab"
PAT = re.compile(r"(<!-- BEGIN (demo-code|demo-output|lab-source) ([^ ]+) -->)(.*?)(<!-- END \2 \3 -->)", re.S)


def func_source(rel: str, name: str) -> str:
    path = LAB / rel
    src = path.read_text()
    if path.suffix in (".php", ".js"):
        return src.strip()
    tree = ast.parse(src)
    lines = src.splitlines()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            start = min([d.lineno for d in node.decorator_list] + [node.lineno]) - 1
            return "\n".join(lines[start:node.end_lineno])
    raise KeyError(f"{name} not found in {rel}")


def render(kind: str, ref: str) -> str:
    if kind == "demo-code":
        f = next((LAB / "solves").glob(f"{ref}_*.py"))
        return f"\n_File: `LAB/web-lab/solves/{f.name}`_\n\n```python\n{f.read_text().strip()}\n```\n"
    if kind == "demo-output":
        out = (LAB / "results" / f"{ref}.txt").read_text().strip()
        return f"\n```text\n$ python3 solves/{next((LAB / 'solves').glob(f'{ref}_*.py')).name}\n{out}\n```\n"
    rel, _, name = ref.partition(":")
    lang = {"php": "php", "js": "javascript"}.get(rel.rsplit(".", 1)[-1], "python")
    body = func_source(rel, name) if name else (LAB / rel).read_text().strip()
    return f"\n_Vulnerable code: `LAB/web-lab/{rel}`_\n\n```{lang}\n{body}\n```\n"


def main():
    changed, errors = 0, 0
    files = sys.argv[1:] or [str(p) for p in (ROOT / "KNOWLEDGE").rglob("*.md")]
    for fn in files:
        p = Path(fn)
        text = p.read_text()

        def rep(m):
            nonlocal errors
            try:
                return m.group(1) + render(m.group(2), m.group(3)) + m.group(5)
            except (StopIteration, KeyError, FileNotFoundError) as e:
                errors += 1
                print(f"ERROR {p.name}: {m.group(2)} {m.group(3)}: {e}")
                return m.group(0)

        new = PAT.sub(rep, text)
        if new != text:
            p.write_text(new)
            changed += 1
    print(f"synced {changed} file(s), {errors} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

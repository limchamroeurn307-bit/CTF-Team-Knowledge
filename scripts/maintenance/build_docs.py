#!/usr/bin/env python3
"""Build the two Google Drive documents from the repository Markdown (GitHub is the source of truth).

    python3 scripts/maintenance/build_docs.py

Outputs (dist/ is git-ignored):
  dist/CTF_Preparation_Handbook.docx  README + fundamentals + every knowledge/*.md guide
  dist/CTF_Challenge_Archive.docx     KNOWLEDGE_INDEX (archive tables) + every challenges/**/writeup.md + template
Upload each by updating the existing Google Doc (same file ID), never by creating a duplicate.
Links to repository files become GitHub links (the repo is private: team members need access).
Requires: pandoc, node + npm package `docx` (for the reference styles).
"""
import datetime as dt
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
BUILD = ROOT / "dist" / "build"
TODAY = dt.date.today().isoformat()
GITHUB = "https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge/blob/main/"

LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")


def read(rel):
    return (ROOT / rel).read_text()


# ---------------------------------------------------------------- markdown assembly
class Assembler:
    """Concatenate Markdown files, demote headings, give each file an anchor and rewrite links."""

    def __init__(self):
        self.anchor = {}            # absolute path -> anchor id
        self.parts = []

    def register(self, rel, anchor):
        self.anchor[(ROOT / rel).resolve()] = anchor

    def fix_links(self, text, src: Path):
        def rep(m):
            label, target = m.group(1), m.group(2)
            if target.startswith(("http://", "https://", "mailto:", "javascript:")):
                return m.group(0)
            path, _, frag = target.partition("#")
            if not path:                                     # same-file anchor
                return f"[{label}](#{self.anchor.get(src.resolve(), frag)})"
            dest = (src.parent / path).resolve()
            if dest in self.anchor:
                return f"[{label}](#{frag or self.anchor[dest]})"
            try:
                return f"[{label}]({GITHUB}{dest.relative_to(ROOT).as_posix()})"
            except ValueError:
                return label
        return LINK.sub(rep, text)

    def add(self, rel, anchor, demote=1, title=None):
        src = ROOT / rel
        lines, out, fence = src.read_text().splitlines(), [], False
        first = True
        for ln in lines:
            if ln.lstrip().startswith("```"):
                fence = not fence
            if not fence and re.match(r"#{1,5} ", ln):
                ln = "#" * demote + ln
                if first:
                    if title:
                        ln = "#" * (1 + demote) + " " + title
                    ln += f" {{#{anchor}}}"
                    first = False
            out.append(ln)
        out = [ln.replace("\\|", "\u2223") if ln.lstrip().startswith("|") else ln for ln in out]
        text = "\n".join(out)
        text = re.sub(r"<!-- (BEGIN|END) [^>]*-->", "", text)
        text = re.sub(r"</?details>|<summary>.*?</summary>", "", text)
        self.parts.append(self.fix_links(text, src))

    def raw(self, md):
        self.parts.append(md)

    def text(self):
        return "\n\n".join(self.parts) + "\n"


PAGEBREAK = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```'


def cover(title, subtitle, lines):
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
    paras = "".join(f'<w:p><w:pPr><w:spacing w:after="60"/></w:pPr><w:r><w:rPr><w:color w:val="4B5563"/><w:sz w:val="24"/></w:rPr><w:t xml:space="preserve">{esc(l)}</w:t></w:r></w:p>' for l in lines)
    return ("```{=openxml}\n"
            '<w:p><w:pPr><w:spacing w:before="2400"/></w:pPr></w:p>'
            f'<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>{esc(title)}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:pStyle w:val="Subtitle"/></w:pPr><w:r><w:t>{esc(subtitle)}</w:t></w:r></w:p>'
            '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="1F3864"/></w:pBdr></w:pPr></w:p>'
            f"{paras}\n```\n\n{PAGEBREAK}\n")


TABLE_STYLE = (
    '<w:style w:type="table" w:customStyle="1" w:styleId="Table"><w:name w:val="Table"/><w:basedOn w:val="TableNormal"/>'
    '<w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="19"/></w:rPr>'
    '<w:tblPr><w:tblBorders>'
    + "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="C7CDD6"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    + '</w:tblBorders><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
    '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
    '<w:tblStylePr w:type="firstRow"><w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr>'
    '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="2E5597"/></w:tcPr></w:tblStylePr></w:style>')


def add_table_style(docx_path):
    """docx-js can't declare table styles; add pandoc's "Table" style to styles.xml directly."""
    import shutil, tempfile
    tmp = Path(tempfile.mkdtemp()) / "ref.docx"
    with zipfile.ZipFile(docx_path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/styles.xml":
                data = data.replace(b"</w:styles>", TABLE_STYLE.encode() + b"</w:styles>")
            zout.writestr(item, data)
    shutil.move(tmp, docx_path)


def pandoc_docx(md_text, out, header):
    BUILD.mkdir(parents=True, exist_ok=True)
    ref = BUILD / "reference.docx"
    subprocess.run(["node", str(ROOT / "scripts/maintenance/make_reference_docx.js"), header, str(ref)], check=True,
                   capture_output=True)
    add_table_style(ref)
    src = BUILD / (out.stem + ".md")
    src.write_text(md_text)
    subprocess.run(["pandoc", str(src), "-f", "markdown+raw_attribute+lists_without_preceding_blankline-auto_identifiers+gfm_auto_identifiers",
                    "-o", str(out), "--reference-doc", str(ref), "--highlight-style", "tango",
                    "--resource-path", str(ROOT)], check=True)
    subprocess.run(["zip", "-dq", str(out), "*/"], capture_output=True)   # drop folder entries
    print("wrote", out.relative_to(ROOT), f"({out.stat().st_size // 1024} KB)")


def build_handbook():
    guides = sorted((ROOT / "knowledge").glob("*.md"), key=lambda p: (p.name != "fundamentals.md", p.name))
    a = Assembler()
    a.register("README.md", "about")
    for g in guides:
        a.register(g.relative_to(ROOT).as_posix(), "guide-" + g.stem)
    a.raw(cover("CTF Preparation Handbook", "Team knowledge base · generated from GitHub",
                [f"Generated {TODAY} from the CTF-Team-Knowledge repository (main).",
                 "Source of truth: GitHub. Edit the Markdown there, then regenerate this Doc.",
                 "Verified examples were executed in the local labs under scripts/labs/."]))
    a.add("README.md", "about", title="About this handbook")
    for g in guides:
        a.raw(PAGEBREAK)
        a.add(g.relative_to(ROOT).as_posix(), "guide-" + g.stem)
    pandoc_docx(a.text(), DIST / "CTF_Preparation_Handbook.docx", "CTF Preparation Handbook")


def build_archive():
    records = sorted((ROOT / "challenges").glob("*/*/*/writeup.md")) if (ROOT / "challenges").exists() else []
    a = Assembler()
    a.register("KNOWLEDGE_INDEX.md", "index")
    a.register("CHALLENGE_TEMPLATE.md", "template")
    for r in records:
        a.register(r.relative_to(ROOT).as_posix(), "rec-" + r.parent.name)
    a.raw(cover("CTF Challenge Archive", "Index and records of real competition challenges",
                [f"Generated {TODAY} from the CTF-Team-Knowledge repository (main).",
                 f"{len(records)} challenge record(s). Full files and solve scripts are linked on GitHub."]))
    a.add("KNOWLEDGE_INDEX.md", "index", title="Index")
    for r in records:
        a.raw(PAGEBREAK)
        a.add(r.relative_to(ROOT).as_posix(), "rec-" + r.parent.name)
    a.raw(PAGEBREAK)
    a.add("CHALLENGE_TEMPLATE.md", "template", title="Record template")
    pandoc_docx(a.text(), DIST / "CTF_Challenge_Archive.docx", "CTF Challenge Archive")


if __name__ == "__main__":
    build_handbook()
    build_archive()

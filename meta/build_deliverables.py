#!/usr/bin/env python3
"""Build the distributable files from the canonical Markdown into dist/.

    python3 meta/build_deliverables.py            # all
    python3 meta/build_deliverables.py handbook   # one of: handbook exercises cheatsheet toolkit repo

Outputs:
  dist/CTF_Team_Master_Handbook.docx     pandoc + meta/reference.docx (built by make_reference_docx.js)
  dist/CTF_Practice_Exercises.docx       exercises (part 1) + separate answer key (part 2)
  dist/CTF_Competition_Cheat_Sheets.pdf  pandoc HTML -> headless Chrome PDF
  dist/CTF_Toolkit.zip                   SCRIPTS/ctf-toolkit
  dist/CTF-Team-Knowledge-repo.zip       whole repository incl. .git (for pushing later)
"""
import datetime as dt
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
BUILD = ROOT / "dist" / "build"
TODAY = dt.date.today().isoformat()
sys.path.insert(0, str(ROOT / "meta"))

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
                return f"[{label}](#{self.anchor[dest]})"
            try:
                shown = dest.relative_to(ROOT).as_posix()
            except ValueError:
                shown = path
            return f"{label} (`{shown}`)" if "`" not in label else f"{label} ({shown})"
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
    subprocess.run(["node", str(ROOT / "meta/make_reference_docx.js"), header, str(ref)], check=True,
                   capture_output=True)
    add_table_style(ref)
    src = BUILD / (out.stem + ".md")
    src.write_text(md_text)
    subprocess.run(["pandoc", str(src), "-f", "markdown+raw_attribute+lists_without_preceding_blankline-auto_identifiers+gfm_auto_identifiers",
                    "-o", str(out), "--reference-doc", str(ref), "--highlight-style", "tango",
                    "--resource-path", str(ROOT)], check=True)
    subprocess.run(["zip", "-dq", str(out), "*/"], capture_output=True)   # drop folder entries
    print("wrote", out.relative_to(ROOT), f"({out.stat().st_size // 1024} KB)")


def toc(entries):
    """entries: list of (level, title, anchor)"""
    out = ["# Table of Contents {#toc}", ""]
    for lvl, title, anc in entries:
        out.append(f"{'    ' * (lvl - 1)}- [{title}](#{anc})")
    return "\n".join(out) + "\n\n" + PAGEBREAK


def web_chapters():
    return sorted((ROOT / "KNOWLEDGE/Web").glob("[0-9][0-9]-*.md"))


def chapter_title(p):
    return re.match(r"# (.+)", p.read_text()).group(1)


# ---------------------------------------------------------------- handbook
def build_handbook():
    from taxonomy import coverage, iter_types, load_status, status_of
    a = Assembler()
    shared = [("KNOWLEDGE/Shared-Fundamentals/01-universal-ctf-solving-workflow.md", "sf-01"),
              ("KNOWLEDGE/Shared-Fundamentals/02-team-competition-strategy.md", "sf-02"),
              ("KNOWLEDGE/Shared-Fundamentals/03-ai-assisted-ctf-solving.md", "sf-03")]
    web = [(p.relative_to(ROOT).as_posix(), f"web-{p.name[:2]}") for p in web_chapters()]
    others = [("KNOWLEDGE/Web/README.md", "web-guide"), ("SCRIPTS/ctf-toolkit/README.md", "toolkit"),
              ("TRAINING/README.md", "training"), ("CHALLENGES/README.md", "archive"),
              ("TEMPLATES/challenge_record_template.md", "tpl-record"), ("KNOWLEDGE/SOLUTIONS.md", "solutions"),
              ("KNOWLEDGE/GLOSSARY.md", "glossary"), ("KNOWLEDGE/REFERENCES.md", "references"),
              ("KNOWLEDGE/INDEX.md", "kb-index"), ("CHALLENGES/CHALLENGE_INDEX.md", "chal-index")]
    for rel, anc in shared + web + others:
        a.register(rel, anc)

    status = load_status()
    a.raw(cover("CTF Team Master Handbook", "Recognise · Solve · Automate · Document",
                [f"Version 0.1 · {TODAY}", "Four-player team: P1 RE + Forensics · P2 Crypto · P3 PWN · P4 Web · all OSINT",
                 "Session 1 scope: shared foundation + complete Web Exploitation category (42 types, all demos executed)",
                 "Canonical source: CTF-Team-Knowledge repository (Markdown). This document is generated; edit the source."]))
    entries = [(1, "How to Use This Handbook", "use"), (1, "Part I. Team Structure and Learning Roadmap", "part1"),
               (1, "Part II. Universal Methodology", "part2")]
    entries += [(2, chapter_title(ROOT / r), anc) for r, anc in shared]
    entries += [(1, "Part III. Web Exploitation", "part3"), (2, "Web Category Guide", "web-guide")]
    entries += [(2, chapter_title(ROOT / r), anc) for r, anc in web]
    entries += [(1, "Part IV. Reusable Scripts Reference", "toolkit"), (1, "Part V. Training and Mock Competitions", "training"),
                (1, "Part VI. Competition Quick Reference (Web)", "quickref"),
                (1, "Part VII. Challenge Archive and Templates", "part7"),
                (1, "Appendix A. Coverage Status and Planned Chapters", "coverage"),
                (1, "Appendix B. Solutions Pattern Library", "solutions"), (1, "Appendix C. Glossary", "glossary"),
                (1, "Appendix D. References", "references")]
    a.raw(toc(entries))

    a.raw(f"""# How to Use This Handbook {{#use}}

- **Every challenge type** has the same ten sections: **A** overview · **B** recognition · **C** required knowledge · **D** tools · **E** step-by-step method · **F** worked demonstration · **G** scripts · **H** mistakes · **I** advanced · **J** competition quick reference.
- **In a timed competition,** jump straight to section J of the relevant chapter, or to Part VI.
- **"Verified"** means the worked demonstration was executed against the local lab (`LAB/web-lab`) and recovered its flag. The code and output printed in section F are copied from that run, not written by hand. Latest run: **42/42 PASS**.
- Code in section G (snippets) is syntax-checked; scripts in the toolkit are tested by `SCRIPTS/ctf-toolkit/tests/run_tests.py` (28/28 checks pass).
- **Scope of this version:** the shared foundation and the Web category are complete. Reverse Engineering, Digital Forensics, Cryptography, PWN, OSINT and Misc are **planned** (Appendix A). No content for them has been invented here.

**Coverage at build time**

{coverage()}

> ⚠️ Everything in this handbook is for CTF targets and your own labs only. The lab is intentionally vulnerable and binds to 127.0.0.1.

{PAGEBREAK}

# Part I. Team Structure and Learning Roadmap {{#part1}}

| Player | Specialty | Main responsibilities | Shared |
|---|---|---|---|
| P1 | Reverse Engineering + Digital Forensics | static/dynamic analysis, assembly, malware, memory/disk/network forensics, file formats | OSINT, Misc |
| P2 | Cryptography | classical, modern weaknesses, RSA/number theory, symmetric, hashing, implementation bugs | OSINT, Misc |
| P3 | PWN / Binary Exploitation | stack/heap, ROP, format strings, mitigations, pwntools | OSINT, Misc |
| P4 | Web Exploitation | web vulns, auth/authz, injection, client/server-side, APIs, logic | OSINT, Misc |

**Everyone** must handle: Linux CLI, Python scripting, networking basics, file identification, encoding/decoding, HTTP, Git, and writing records. Specialise, but every player can run the first 15 minutes of any category using the universal workflow (Part II).

The detailed learning roadmap, weekly rhythm, milestones and mock-competition plan are in **Part V**.

{PAGEBREAK}

# Part II. Universal Methodology {{#part2}}
""")
    for rel, anc in shared:
        a.add(rel, anc)
        a.raw(PAGEBREAK)
    a.raw("# Part III. Web Exploitation {#part3}")
    a.add("KNOWLEDGE/Web/README.md", "web-guide", title="Web Category Guide")
    a.raw(PAGEBREAK)
    for rel, anc in web:
        a.add(rel, anc)
        a.raw(PAGEBREAK)
    a.add("SCRIPTS/ctf-toolkit/README.md", "toolkit", demote=0, title="Part IV. Reusable Scripts Reference")
    a.raw("Full source code of every script is in `CTF_Toolkit.zip` and in `SCRIPTS/ctf-toolkit/` of the repository. "
          "Each script's purpose, dependencies, options, error handling and limitations are in its docstring "
          "(`python3 <script> --help`), and usage examples appear in the relevant chapters' section G.\n\n" + PAGEBREAK)
    a.add("TRAINING/README.md", "training", demote=0, title="Part V. Training and Mock Competitions")
    a.raw("The 42 web practice exercises (with hints) and their separate answer key are in **CTF_Practice_Exercises.docx**.\n\n" + PAGEBREAK)
    a.raw(quickref_md(heading_level=1, anchor="quickref") + "\n\n" + PAGEBREAK)
    a.raw("# Part VII. Challenge Archive and Templates {#part7}")
    a.add("CHALLENGES/README.md", "archive")
    a.add("TEMPLATES/challenge_record_template.md", "tpl-record", title="Challenge Record Template")
    a.add("CHALLENGES/CHALLENGE_INDEX.md", "chal-index")
    a.raw(PAGEBREAK)
    planned = {}
    for cat, g, n, t, rel in iter_types():
        if status_of(rel, status) == "planned":
            planned.setdefault(cat, []).append(f"{n:02d} {t}")
    cov = ["# Appendix A. Coverage Status and Planned Chapters {#coverage}", "",
           "These challenge types are in the taxonomy but **not written yet**. They will be added in later sessions "
           "with the same A–J structure and executed demos.", ""]
    for cat, items in planned.items():
        cov += [f"**{cat.replace('-', ' ')}** ({len(items)}): " + " · ".join(items), ""]
    a.raw("\n".join(cov) + "\n\n" + PAGEBREAK)
    a.add("KNOWLEDGE/SOLUTIONS.md", "solutions", demote=0, title="Appendix B. Solutions Pattern Library")
    a.raw(PAGEBREAK)
    a.add("KNOWLEDGE/GLOSSARY.md", "glossary", demote=0, title="Appendix C. Glossary")
    a.add("KNOWLEDGE/REFERENCES.md", "references", demote=0, title="Appendix D. References")
    pandoc_docx(a.text(), DIST / "CTF_Team_Master_Handbook.docx", "CTF Team Master Handbook · v0.1")


def section_j(path):
    t = path.read_text()
    m = re.search(r"## J\. Competition quick reference\n(.*?)(?=\n## |\Z)", t, re.S)
    return m.group(1).strip() if m else ""


def quickref_md(heading_level=1, anchor="quickref"):
    h = "#" * heading_level
    out = [f"{h} Part VI. Competition Quick Reference (Web) {{#{anchor}}}" if anchor else f"{h} Web Quick Reference", "",
           "Section J of every web chapter, collected. Universal checklist and decision tree: Part II (chapter 01).", ""]
    for p in web_chapters():
        out += [f"{h}# {chapter_title(p)}", "", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", section_j(p)), ""]
    return "\n".join(out)


# ---------------------------------------------------------------- exercises
def build_exercises():
    from build_exercises import EX, TRACKS
    md = [cover("CTF Practice Exercises", "Web Exploitation · 42 lab exercises",
                [f"Version 0.1 · {TODAY}", "Part 1: exercises with hints (no solutions)",
                 "Part 2: answer key (separate, for instructors or after solving)",
                 "Other categories: planned (see the handbook, Appendix A)"]),
          "# How to Use These Exercises", "",
          "1. Start the lab: `cd LAB/web-lab && pip install -r requirements.txt && python3 run_all.py --serve`.",
          "2. Victim app `http://localhost:5000` · attacker box `http://localhost:5001` (`POST /page/<path>` hosts content, "
          "`GET /log` shows exfiltrated data) · admin bot `GET /bot/visit?demo=NN&url=<lab URL>`.",
          "3. Timebox: Beginner 20 min, Intermediate 40 min, Advanced 60 min. Then hint 1; after another timebox, hint 2.",
          "4. Record every attempt (solved or not) with the challenge record template, noting time, hints used and whether AI was used.",
          "5. Log results in `CTF_Team_Progress_Tracker.xlsx` → *Practice Log*.", "",
          "**Verification:** a flag is correct if it matches `FLAG{...}` and the instructor's `python3 run_all.py NN` check passes "
          "(the expected flags are in `LAB/web-lab/flags.py`, which students shouldn't open).", "", PAGEBREAK,
          "# Part 1. Exercises", ""]
    for diff, title in TRACKS.items():
        md += [f"## {title}", ""]
        for (n, name, d, brief, target, tools, outcome, h1, h2, _sol) in EX:
            if d != diff:
                continue
            md += [f"### W{n}. {name}", "",
                   "| Objective | Difficulty | Category | Target | Required tools |", "|---|---|---|---|---|",
                   f"| Recover `FLAG{{...}}` | {d} | Web | `{target}` | {tools} |", "",
                   f"> *{brief}*", "",
                   f"**Learning outcome:** {outcome}.", "",
                   f"**Hint 1** (after the timebox): {h1}", "",
                   f"**Hint 2** (after a second timebox): {h2}", "",
                   "**Verification:** submit the flag to your instructor, or self-check with the lab runner.", ""]
    md += [PAGEBREAK, "# Part 2. Answer Key", "",
           "> ⚠️ Do not read before attempting. Each solution is a summary; the full, executed walkthrough is section F of the "
           "matching chapter in the handbook.", "",
           "| # | Exercise | Solution | Handbook | Verify |", "|---|---|---|---|---|"]
    for (n, name, d, *_r, sol) in EX:
        md.append(f"| W{n} | {name} | {sol.replace('|', '/')} | Web chapter {n} §F | `run_all.py {n}` |")
    pandoc_docx("\n".join(md) + "\n", DIST / "CTF_Practice_Exercises.docx", "CTF Practice Exercises · v0.1")


# ---------------------------------------------------------------- cheat sheet PDF
CSS = """
@page { size: A4; margin: 12mm 11mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 8.6pt; line-height: 1.3; color: #111; }
h1 { font-size: 15pt; color: #1F3864; border-bottom: 2px solid #1F3864; margin: 0 0 6px; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 10.5pt; color: #2E5597; margin: 9px 0 3px; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 2px 0 6px; page-break-inside: avoid; }
td, th { border: 1px solid #cbd5e1; padding: 2px 5px; vertical-align: top; }
td:first-child { width: 18%; font-weight: bold; background: #f1f5f9; }
code { font-family: 'DejaVu Sans Mono', Consolas, monospace; font-size: 7.8pt; background: #f3f4f6; }
pre { background: #f3f4f6; padding: 4px 6px; font-size: 7.6pt; line-height: 1.2; page-break-inside: avoid; white-space: pre-wrap; }
ul { margin: 2px 0 4px 14px; padding: 0; } li { margin: 0; }
.cols { column-count: 2; column-gap: 10px; }
p.meta { color: #555; }
"""


def build_cheatsheet():
    wf = read("KNOWLEDGE/Shared-Fundamentals/01-universal-ctf-solving-workflow.md")
    checklist_tree = wf[wf.index("**Universal checklist**"):]
    team = read("KNOWLEDGE/Shared-Fundamentals/02-team-competition-strategy.md")
    team_j = team[team.index("## F–J. Quick reference") + len("## F–J. Quick reference"):]
    ai = read("KNOWLEDGE/Shared-Fundamentals/03-ai-assisted-ctf-solving.md")
    ai_j = ai[ai.index("## H–J. Quick reference") + len("## H–J. Quick reference"):]
    webguide = read("KNOWLEDGE/Web/README.md")
    first15 = webguide[webguide.index("## 1. The first 15 minutes"):webguide.index("## 2. Symptom")]
    symptoms = webguide[webguide.index("## 2. Symptom"):webguide.index("## 3. Chapters")]
    strip = lambda s: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    md = [f"# CTF Competition Cheat Sheets", "", f"<p class='meta'>v0.1 · {TODAY} · CTF Team · Web + universal. Other categories: planned.</p>", "",
          "## Universal workflow", strip(checklist_tree), "",
          "## Team rules", strip(team_j), "", "## AI use", strip(ai_j), "",
          "# Web: first 15 minutes and symptom map", strip(first15).replace("## 1. ", "## "),
          strip(symptoms).replace("## 2. ", "## "), "",
          "# Web: per-type quick reference", ""]
    for p in web_chapters():
        md += [f"## {chapter_title(p)}", "", strip(section_j(p)), ""]
    BUILD.mkdir(parents=True, exist_ok=True)
    src, css, html = BUILD / "cheatsheet.md", BUILD / "cheatsheet.css", BUILD / "cheatsheet.html"
    src.write_text("\n".join(md))
    css.write_text(CSS)
    subprocess.run(["pandoc", str(src), "-f", "markdown+lists_without_preceding_blankline", "-s", "--metadata", "title=CTF Competition Cheat Sheets", "-V", "title=",
                    "--css", css.name, "-o", str(html)], check=True, cwd=BUILD)
    from playwright.sync_api import sync_playwright
    out = DIST / "CTF_Competition_Cheat_Sheets.pdf"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("LAB_CHROME", "/usr/bin/google-chrome"),
                              args=["--no-sandbox", "--disable-background-networking"])
        pg = b.new_page()
        pg.goto(html.as_uri())
        pg.pdf(path=str(out), format="A4", print_background=True, display_header_footer=True,
               header_template="<span></span>",
               footer_template="<div style='font-size:7pt;width:100%;text-align:center;color:#666'>CTF Cheat Sheets · "
                               "<span class='pageNumber'></span>/<span class='totalPages'></span></div>",
               margin={"top": "12mm", "bottom": "14mm", "left": "11mm", "right": "11mm"})
        b.close()
    print("wrote", out.relative_to(ROOT), f"({out.stat().st_size // 1024} KB)")


# ---------------------------------------------------------------- zips
def build_toolkit_zip():
    out = DIST / "CTF_Toolkit.zip"
    base = ROOT / "SCRIPTS/ctf-toolkit"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(base.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, Path("ctf-toolkit") / f.relative_to(base))
    print("wrote", out.relative_to(ROOT), f"({len(zipfile.ZipFile(out).namelist())} files)")


def build_repo_zip():
    out = DIST / "CTF-Team-Knowledge-repo.zip"
    skip = {"dist", "__pycache__", "node_modules"}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ROOT.rglob("*")):
            rel = f.relative_to(ROOT)
            if f.is_file() and not (set(rel.parts) & skip):
                z.write(f, Path("CTF-Team-Knowledge") / rel)
    print("wrote", out.relative_to(ROOT), f"({out.stat().st_size // 1024} KB)")


def build_gdocs():
    """Docx sources for the three other central Google Docs (converted on upload)."""
    a = Assembler()
    for rel, anc in [("CHALLENGES/README.md", "archive"), ("CHALLENGES/CHALLENGE_INDEX.md", "chal-index")]:
        a.register(rel, anc)
    a.raw(f"# CTF Challenge Archive and Index\n\nGenerated {TODAY} from the repository (canonical source: "
          "`CHALLENGES/CHALLENGE_INDEX.md`). Each challenge's full record lives in "
          "`CHALLENGES/<year>/<event>/<category>/<slug>/writeup.md`.\n")
    a.add("CHALLENGES/CHALLENGE_INDEX.md", "chal-index")
    a.add("CHALLENGES/README.md", "archive")
    pandoc_docx(a.text(), BUILD / "CTF_Challenge_Archive_and_Index.docx", "CTF Challenge Archive and Index")
    qr = quickref_md(heading_level=1, anchor=None).replace("# Web Quick Reference", "# Competition Quick Reference (Web)")
    wf = read("KNOWLEDGE/Shared-Fundamentals/01-universal-ctf-solving-workflow.md")
    head = (f"# Competition Quick Reference\n\nGenerated {TODAY}. Universal checklist and decision tree first, then section J "
            "of every web chapter. Other categories: planned.\n\n" + wf[wf.index("**Universal checklist**"):])
    pandoc_docx(head + "\n\n" + qr, BUILD / "Competition_Quick_Reference.docx", "Competition Quick Reference")
    b = Assembler()
    b.add("TRAINING/README.md", "training", demote=0, title="Team Training and Progress Guide")
    b.raw("Exercises: CTF_Practice_Exercises.docx. Tracking: CTF_Team_Progress_Tracker.xlsx.")
    pandoc_docx(b.text(), BUILD / "Team_Training_and_Progress_Guide.docx", "Team Training and Progress Guide")


TARGETS = {"gdocs": build_gdocs, "handbook": build_handbook, "exercises": build_exercises, "cheatsheet": build_cheatsheet,
           "toolkit": build_toolkit_zip, "repo": build_repo_zip}

if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    for name in (sys.argv[1:] or list(TARGETS)):
        TARGETS[name]()

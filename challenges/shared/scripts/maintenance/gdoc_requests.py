#!/usr/bin/env python3
"""Turn repository Markdown into Google Docs batchUpdate requests that rebuild a Doc IN PLACE
(same file ID and link), for the Google Docs connector / API.

    python3 challenges/shared/scripts/maintenance/gdoc_requests.py handbook --end END --out DIR [--max-kb 45]
    python3 challenges/shared/scripts/maintenance/gdoc_requests.py archive  --end END --out DIR

Handbook = README + challenges/shared/README.md + the category/type index (links to GitHub).
Archive  = the challenge archive section of KNOWLEDGE_INDEX.md (links to each writeup on GitHub).

END is the body end index of the current Doc (from a documents.get read). Output: DIR/batch_NN.json,
each a list of requests. Batch 00 first deletes the old body [1, END-1). Send the batches in order,
each guarded with writeControl.requiredRevisionId from a fresh read.

Supported Markdown: headings, paragraphs, '-'/'1.' lists, tables, ``` code blocks, '>' quotes,
**bold**, `code` (plain unless --code-style), [links](...). Relative links become GitHub links; '#anchor' links become plain text.
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GITHUB = "https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge/blob/main/"
MONO = {"fontFamily": "Roboto Mono"}
CODE_RGB = {"red": 0.6, "green": 0.1, "blue": 0.1}
SHADE = {"backgroundColor": {"color": {"rgbColor": {"red": 0.95, "green": 0.95, "blue": 0.95}}}}
CODE_STYLE = False
INLINE = re.compile(r"\*\*(.+?)\*\*|``(.+?)``|`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)")


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def inline(text, src):
    """Strip inline markdown; return plain text and spans (start, end, kind, extra) in UTF-16 units."""
    out, spans, pos = "", [], 0
    for m in INLINE.finditer(text):
        out += text[pos:m.start()]
        start = u16(out)
        if m.group(1) is not None:
            inner, sub = inline(m.group(1), src)
            for s in sub:
                spans.append((start + s[0], start + s[1], s[2], s[3]))
            out += inner
            spans.append((start, u16(out), "bold", None))
        elif m.group(2) is not None or m.group(3) is not None:
            out += (m.group(2) or m.group(3)).strip()
            spans.append((start, u16(out), "code", None))
        else:
            label, target = m.group(4), m.group(5)
            inner, sub = inline(label, src)
            for s in sub:
                spans.append((start + s[0], start + s[1], s[2], s[3]))
            out += inner
            url = None
            if target.startswith(("http://", "https://")):
                url = target
            elif not target.startswith("#"):
                path = (src.parent / target.split("#")[0]).resolve()
                try:
                    url = GITHUB + path.relative_to(ROOT).as_posix()
                except ValueError:
                    url = None
            if url:
                spans.append((start, u16(out), "link", url))
        pos = m.end()
    out += text[pos:]
    return out, spans


def blocks(md, src, demote=0):
    """Yield ('para', style, text) / ('list', kind, items) / ('table', rows) / ('code', text)."""
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            yield ("code", "\n".join(lines[i + 1:j]))
            i = j + 1
            continue
        if not ln.strip() or ln.strip() == "---" or ln.strip().startswith("<!--"):
            i += 1
            continue
        m = re.match(r"(#{1,6}) (.+)", ln)
        if m:
            lvl = min(len(m.group(1)) + demote, 6)
            yield ("para", f"HEADING_{lvl}", m.group(2).strip())
            i += 1
            continue
        if ln.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                row = lines[i].strip().strip("|").replace("\\|", "∣")
                cells = [c.strip() for c in row.split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            yield ("table", rows)
            continue
        if re.match(r"\s*(- |\* |\d+\. )", ln):
            kind = "num" if re.match(r"\s*\d+\. ", ln) else "bullet"
            items = []
            while i < len(lines) and re.match(r"\s*(- |\* |\d+\. )", lines[i]):
                items.append(re.sub(r"^\s*(- |\* |\d+\. )", "", lines[i]))
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"\s*(- |\* |\d+\. )", lines[i]):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            yield ("list", kind, items)
            continue
        para = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6} |\s*\||```|\s*(- |\* |\d+\. ))", lines[i]):
            para.append(lines[i])
            i += 1
        text = " ".join(p.strip() for p in para)
        if text.startswith(">"):
            text = re.sub(r"^>\s?", "", text).replace(" > ", " ")
            yield ("para", "QUOTE", text)
        else:
            yield ("para", "NORMAL_TEXT", text)


class Builder:
    def __init__(self, end, max_bytes):
        self.batches, self.cur = [[]], []
        self.max = max_bytes
        self.c = 1                                   # start of the final (empty) paragraph
        if end > 2:
            self.cur.append({"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end - 1}}})
        # reset whatever style the surviving final paragraph had
        self.cur.append({"updateParagraphStyle": {"range": {"startIndex": 1, "endIndex": 2},
                         "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"}, "fields": "namedStyleType"}})
        self.src = ROOT

    def flush_if_big(self):
        if len(json.dumps(self.cur)) > self.max:
            self.batches[-1] = self.cur
            self.batches.append([])
            self.cur = []

    def styles(self, base, spans):
        r = []
        for s, e, kind, extra in spans:
            rng = {"startIndex": base + s, "endIndex": base + e}
            if e <= s:
                continue
            if kind == "bold":
                r.append({"updateTextStyle": {"range": rng, "textStyle": {"bold": True}, "fields": "bold"}})
            elif kind == "code":
                if not CODE_STYLE:      # off by default: one request per code span triples the upload size
                    continue
                r.append({"updateTextStyle": {"range": rng, "textStyle": {"weightedFontFamily": MONO,
                          "foregroundColor": {"color": {"rgbColor": CODE_RGB}}}, "fields": "weightedFontFamily,foregroundColor"}})
            else:
                r.append({"updateTextStyle": {"range": rng, "textStyle": {"link": {"url": extra}}, "fields": "link"}})
        return r

    def para(self, style, md_text):
        text, spans = inline(md_text, self.src)
        n = u16(text) + 1
        c = self.c
        self.cur.append({"insertText": {"location": {"index": c}, "text": text + "\n"}})
        rng = {"startIndex": c, "endIndex": c + n}
        if style == "QUOTE":
            self.cur.append({"updateParagraphStyle": {"range": rng, "paragraphStyle": {
                "indentStart": {"magnitude": 18, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": {"red": 1, "green": 0.96, "blue": 0.85}}}}},
                "fields": "indentStart,shading"}})
        elif style != "NORMAL_TEXT":
            ps = {"namedStyleType": style}
            fields = "namedStyleType"
            if style.startswith("HEADING"):
                ps["keepWithNext"] = True
                fields += ",keepWithNext"
            self.cur.append({"updateParagraphStyle": {"range": rng, "paragraphStyle": ps, "fields": fields}})
        self.cur += self.styles(c, spans)
        self.c += n
        self.flush_if_big()

    def lst(self, kind, items):
        c0, reqs = self.c, []
        texts = [inline(it, self.src) for it in items]
        joined = "".join(t + "\n" for t, _ in texts)
        self.cur.append({"insertText": {"location": {"index": c0}, "text": joined}})
        pos = c0
        for t, spans in texts:
            reqs += self.styles(pos, spans)
            pos += u16(t) + 1
        self.cur.append({"createParagraphBullets": {"range": {"startIndex": c0, "endIndex": pos},
                         "bulletPreset": "NUMBERED_DECIMAL_ALPHA_ROMAN" if kind == "num" else "BULLET_DISC_CIRCLE_SQUARE"}})
        self.cur += reqs
        self.c = pos
        self.flush_if_big()

    def code(self, text):
        c = self.c
        body = text.replace("\t", "    ") + "\n"
        n = u16(body)
        self.cur.append({"insertText": {"location": {"index": c}, "text": body}})
        self.cur.append({"updateTextStyle": {"range": {"startIndex": c, "endIndex": c + n}, "textStyle": {
            "weightedFontFamily": MONO, "fontSize": {"magnitude": 9, "unit": "PT"}}, "fields": "weightedFontFamily,fontSize"}})
        self.cur.append({"updateParagraphStyle": {"range": {"startIndex": c, "endIndex": c + n}, "paragraphStyle": {
            "shading": SHADE, "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 0, "unit": "PT"}},
            "fields": "shading,spaceAbove,spaceBelow"}})
        self.c += n
        self.flush_if_big()

    def table(self, rows):
        C = max(len(r) for r in rows)
        rows = [r + [""] * (C - len(r)) for r in rows]
        R = len(rows)
        cells = [[inline(x, self.src) for x in r] for r in rows]
        i = self.c - 1                               # end of the previous paragraph
        self.cur.append({"insertTable": {"rows": R, "columns": C, "location": {"index": i}}})
        after = i + 3 + R * (2 * C + 1)
        self.cur.append({"updateParagraphStyle": {"range": {"startIndex": after, "endIndex": after + 1},
                         "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"}, "fields": "namedStyleType"}})
        for r in range(R - 1, -1, -1):
            for k in range(C - 1, -1, -1):
                t = cells[r][k][0]
                if t:
                    self.cur.append({"insertText": {"location": {"index": i + 4 + r * (2 * C + 1) + 2 * k}, "text": t}})
        # final positions of each cell's text, then styles
        styl, added = [], 0
        for r in range(R):
            for k in range(C):
                t, spans = cells[r][k]
                start = i + 4 + r * (2 * C + 1) + 2 * k + added
                if r == 0 and t:
                    styl.append({"updateTextStyle": {"range": {"startIndex": start, "endIndex": start + u16(t)},
                                 "textStyle": {"bold": True}, "fields": "bold"}})
                styl += self.styles(start, spans)
                added += u16(t)
        self.cur += styl
        self.cur.append({"updateTextStyle": {"range": {"startIndex": i + 1, "endIndex": after + added},
                         "textStyle": {"fontSize": {"magnitude": 9, "unit": "PT"}}, "fields": "fontSize"}})
        self.cur.append({"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": i + 1},
                         "rowIndex": 0, "columnIndex": 0}, "rowSpan": 1, "columnSpan": C},
                         "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": {"red": 0.85, "green": 0.89, "blue": 0.95}}}},
                         "fields": "backgroundColor"}})
        self.c = after + added
        self.flush_if_big()

    def emit(self, b):
        {"para": lambda b: self.para(b[1], b[2]), "list": lambda b: self.lst(b[1], b[2]),
         "table": lambda b: self.table(b[1]), "code": lambda b: self.code(b[1])}[b[0]](b)

    def add_md(self, rel, demote=0):
        src = ROOT / rel
        self.src = src
        for b in blocks(src.read_text(), src, demote):
            self.emit(b)

    def done(self):
        self.batches[-1] = self.cur
        return [b for b in self.batches if b]


def section(md, start, stop=None):
    """Text of `md` from the heading `start` up to (not including) the heading `stop`."""
    s = md.index(start)
    return md[s:md.index(stop, s)] if stop else md[s:]


def build(which, end, max_bytes):
    """The Docs are a reading layer: overview + indexes that link to GitHub, not copies of every guide."""
    b = Builder(end, max_bytes)
    today = dt.date.today().isoformat()
    idx_path = ROOT / "KNOWLEDGE_INDEX.md"
    idx = idx_path.read_text()
    if which == "handbook":
        b.para("TITLE", "CTF Preparation Handbook")
        b.para("SUBTITLE", f"Updated {today} from the private GitHub repository [CTF-Team-Knowledge](https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge). "
               "This Doc is the overview; type guides, scripts and labs are linked to GitHub, which is the source of truth.")
        b.add_md("README.md")
        b.add_md("challenges/shared/README.md")
        b.src = idx_path
        b.para("HEADING_1", "Category and type index")
        for blk in blocks(section(idx, "## Categories", "## Challenge archive"), idx_path):
            if blk[0] == "table" and "Verified lab solve" in blk[1][0]:      # keep the Doc light: guide link is enough
                drop = blk[1][0].index("Verified lab solve")
                blk = ("table", [[c for k, c in enumerate(r) if k != drop] for r in blk[1]])
            b.emit(blk)
    else:
        recs = sorted((ROOT / "challenges").glob("*/challenge-types/*/*/writeup.md"))
        b.para("TITLE", "CTF Challenge Archive")
        b.para("SUBTITLE", f"Updated {today} from [CTF-Team-Knowledge](https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge). "
               f"{len(recs)} challenge record(s). Each row links to the full writeup, scripts and files on GitHub.")
        b.src = idx_path
        for blk in blocks(section(idx, "## Challenge archive"), idx_path):
            b.emit(blk)
        b.para("HEADING_2", "How to add a challenge")
        b.lst("num", ["Classify the category and exact type; search the index and the repository for an existing record.",
                      "Create `challenges/<category>/challenge-types/<type>/<challenge-name-event-year>/writeup.md` from "
                      "[CHALLENGE_TEMPLATE.md](CHALLENGE_TEMPLATE.md).",
                      "Add reusable lessons to the type guide and the row to KNOWLEDGE_INDEX.md, commit, then refresh this Doc."])
    return b.done()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["handbook", "archive"])
    ap.add_argument("--end", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-kb", type=int, default=45)
    ap.add_argument("--code-style", action="store_true", help="monospace+colour for inline `code` (much larger)")
    a = ap.parse_args()
    CODE_STYLE = a.code_style
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("batch_*.json"):
        f.unlink()
    for n, batch in enumerate(build(a.which, a.end, a.max_kb * 1024)):
        (out / f"batch_{n:02d}.json").write_text(json.dumps(batch, ensure_ascii=False, separators=(",", ":")))
        print(f"batch_{n:02d}.json  {len(batch)} requests  {len(json.dumps(batch, ensure_ascii=False, separators=(',', ':')))//1024} KB")

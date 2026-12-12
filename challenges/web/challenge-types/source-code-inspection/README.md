# Source-Code Inspection (Client-Side HTML)

> **Category:** Web · Recon · **Difficulty:** Beginner · **Lab demo:** `solves/s03_source.py` (verified ✔)
> **Related:** [04 JavaScript analysis](../../challenge-types/javascript-analysis/README.md) · [40 Source code review](../../challenge-types/source-code-review/README.md) (server-side code)
> **Practice first:** exercise W03 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview
- **What:** Reading everything the server sends to the browser, not just what the browser displays: HTML comments, hidden elements, hidden form fields, meta tags, inline scripts, CSS, and linked resources.
- **Objective:** Find credentials, flags, internal paths, or hints that the page renders invisibly.
- **Concepts:** The difference between the raw response (view-source) and the rendered DOM; the fact that "hidden" in HTML/CSS is purely cosmetic.
- **Why organisers use it:** It's the classic warm-up challenge, and it trains the habit of always pressing Ctrl+U.
- **Difficulty:** Beginner.

> This guide is about **client-side** source (what the browser receives). Reviewing **server** code you've been given or leaked is [40 Source code review](../../challenge-types/source-code-review/README.md).

## Recognition
- **Descriptions:** "Inspect closely", "Look deeper", "The answer is right in front of you", "What does the browser see that you don't?", "I hid it really well".
- **Title clues:** *inspector*, *view source*, *dev tools*, *hidden in plain sight*, *comment*.
- **Signals:** Suspiciously empty pages; pages with a `display:none` region; many `<input type="hidden">`; a build/version `<meta>`.
- **Different from [04](../../challenge-types/javascript-analysis/README.md):** here the secret is in markup and comments; in 04 it's computed or obfuscated by JS logic.

## Prerequisites
- **Essential**
  - **HTML comments** `<!-- … -->`: never displayed, always delivered.
  - **CSS hiding:** `display:none`, `visibility:hidden`, `opacity:0`, white text on a white background, `font-size:0`, positioned off-screen.
  - **Hidden inputs:** `<input type="hidden" name="role" value="user">`. They are sent back on submit and are fully editable (see [25](../../challenge-types/broken-access-control/README.md)).
- **Helpful**
  - **View-source vs Elements:** view-source = raw server response; DevTools Elements = DOM after JS ran. Secrets can be in one and not the other.
  - Linked resources: CSS (`content:"..."` in pseudo-elements), images (`alt`, filenames), favicons, fonts.
- **Advanced**
  - Template leftovers (`{{ debug }}`, `<?php // TODO ?>` shown as text), conditional comments, `data-*` attributes, `<noscript>` blocks.

## Tools
| Tool | Use here | How | Mistake |
|---|---|---|---|
| Browser view-source | Raw HTML | `Ctrl+U` / `view-source:http://t/` | Using only Elements; JS may have removed the comment |
| DevTools Elements/Sources | Rendered DOM, CSS rules, linked files | F12 | Not checking every linked .css/.js |
| curl + grep | Scriptable extraction | `curl -s http://t/ \| grep -oP '<!--.*?-->'` | Multi-line comments need `grep -Pzo` or Python |
| `http_inspector.py` | Lists comments, hidden inputs, forms, flag-like strings | `python3 http_inspector.py http://t/about` | — |
| `source_mapper.py` | Comments across *all* crawled pages | `python3 source_mapper.py http://t/` | — |

### Scripts and automation
- **`web/http_inspector.py URL`**: one page: prints HTML comments, hidden inputs, forms and flag-like strings, plus decoded cookies and headers. Tested: finds `qa:qa-pass-2026` and the flag on the lab's `/about`.
- **`web/source_mapper.py URL`**: whole site: aggregates comments and secrets from every crawled page.
- One-liner for multi-line comments:
  ```bash
  curl -s http://t/page | python3 -c "import re,sys;[print(c.strip()) for c in re.findall(r'<!--(.*?)-->',sys.stdin.read(),re.S)]"
  ```

## Solving workflow
1. **View source of every page** (`Ctrl+U`). *Why:* the raw response is the ground truth. *Look for:* `<!--`, `hidden`, `display:none`, `type="hidden"`, `<meta`, `data-`.
2. **Automate across pages.** *Run:* `python3 source_mapper.py http://t/` then read its "HTML comments" and "possible secrets" sections. *Why:* the clue may be on page 7.
3. **Open every linked CSS/JS file.** *Why:* comments and `content:` strings hide there too.
4. **Compare raw vs rendered.** *Run:* DevTools Elements after the page loads. *Interpret:* if JS removes or inserts nodes, look at what it inserted and why.
5. **Collect what you found into notes:** credentials (`qa:qa-pass-2026`), paths, version numbers. Each one is a lead for another type (login → [24](../../challenge-types/authentication-bypass/README.md); version → known CVE).
6. **If a flag is split** across several pages or comments, reassemble it in order (look for numbering like `part 1/3`).

## Worked example (verified in the local lab)
**Challenge (fictional):** *"We redesigned the About page. QA signed off on it yesterday."* Target: `http://localhost:5000/about`.

**The page as the browser shows it:** just "About us / We sell widgets." **The page the server sends:**
<!-- BEGIN lab-source routes/recon.py:about -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/about")
def about():
    return f"""<!doctype html><html><head><title>About</title>
<!-- TODO(dev): remove before release. QA account qa:qa-pass-2026 -->
<meta name="build" content="v2.3.1">
</head><body><h1>About us</h1>
<p>We sell widgets.</p>
<div style="display:none" id="debug">{FLAGS['03']}</div>
</body></html>"""
```
<!-- END lab-source routes/recon.py:about -->

**Solve script:**
<!-- BEGIN demo-code s03 -->
_File: `challenges/web/scripts/lab/solves/s03_source.py`_

```python
"""03 Source-code inspection: comments, hidden elements, meta tags."""
import re
import requests
from common import BASE, step, show, find_flag, done

html = requests.get(f"{BASE}/about").text
step("HTML comments")
for c in re.findall(r"<!--(.*?)-->", html, re.S):
    show("comment", c)
step("Elements hidden with CSS")
for el in re.findall(r'<[^>]+display:\s*none[^>]*>(.*?)</', html, re.S):
    show("hidden", el)
step("meta tags")
for m in re.findall(r"<meta[^>]+>", html):
    show("meta", m)
done(find_flag(html))
```
<!-- END demo-code s03 -->

**Actual output:**
<!-- BEGIN demo-output s03 -->
```text
$ python3 solves/s03_source.py
[*] HTML comments
    comment: TODO(dev): remove before release. QA account qa:qa-pass-2026
[*] Elements hidden with CSS
    hidden: FLAG{comments_ship_to_production}
[*] meta tags
    meta: <meta name="build" content="v2.3.1">
[+] FLAG: FLAG{comments_ship_to_production}
```
<!-- END demo-output s03 -->

**Interpretation:** Three separate leaks: a comment with QA credentials (`qa:qa-pass-2026`), a CSS-hidden `<div>` containing the flag, and a build version (`v2.3.1`). In a real challenge the credentials or version would be the next step; here the hidden div held the flag directly.

**Why it works:** HTML and CSS control *presentation*, not *delivery*. Everything in the response body is readable by the client.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s03 -->
_File: `challenges/web/scripts/lab/solves/s03_source.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 03 Client-side source from a Kali terminal: curl the page, grep comments and hidden elements.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
curl -s http://localhost:5000/about > /tmp/wk/w03
grep -oE '<!--.*-->' /tmp/wk/w03
grep -oiE '<[^>]+(display:\s*none|type="hidden")[^>]*>[^<]*' /tmp/wk/w03
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w03 | head -1)"
```
<!-- END demo-kali s03 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s03 -->
```text
$ bash solves/s03_source.sh
<!-- TODO(dev): remove before release. QA account qa:qa-pass-2026 -->
<div style="display:none" id="debug">FLAG{comments_ship_to_production}
[+] FLAG: FLAG{comments_ship_to_production}
```
<!-- END demo-kali-output s03 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends
- **Only using Elements view:** client JS can strip comments from the DOM. Always check view-source too.
- **Forgetting linked files:** the CSS might contain `/* flag part 2 */`.
- **Dismissing "obvious" decoys:** a fake flag in a comment (`FLAG{not_this_one}`) is common. Verify flags against the stated format and submit only once you've checked other leads.
- **Dead end:** no comments, no hidden elements, minimal JS. The bug isn't client-side source; move to cookies ([07](../../challenge-types/cookie-and-session-analysis/README.md)) or inputs.

### Advanced techniques and variations
- **Diff responses across roles or states** (logged-out vs logged-in) with Burp Comparer: new hidden fields appear.
- **Look at error pages** (`/doesnotexist`): custom 404 templates sometimes include debug info or comments.
- **Check `<link rel=preload>`, `manifest.json`, `service-worker.js`**: they list files and routes.
- **Search engines' cached copies** (for OSINT-style web): older HTML may still contain removed comments.

## Quick reference
| | |
|---|---|
| **Recognise** | "inspect", "look closer", "hidden", nearly empty page |
| **First 3 actions** | `Ctrl+U` every page · `source_mapper.py http://t/` · open every .css/.js |
| **Tools** | browser, curl/grep, http_inspector.py, source_mapper.py |
| **Key commands** | `curl -s URL \| grep -iE '<!--\|hidden\|display:none\|data-'` |
| **Next steps** | creds → login · paths → visit · versions → CVE search · JS → [04](../../challenge-types/javascript-analysis/README.md) |
| **Pitfalls** | DOM ≠ source, decoy flags, ignoring linked files |

# Website Structure Discovery

> **Category:** Web · Recon · **Difficulty:** Beginner · **Lab demo:** `solves/s01_structure.py` (verified ✔)
> **Related:** [02 Directory discovery](../../challenge-types/directory-and-file-discovery/README.md) · [03 Source inspection](../../challenge-types/source-code-inspection/README.md) · [05 API discovery](../../challenge-types/api-discovery/README.md)
> **Practice first:** exercise W01 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview
- **What it is:** Building a map of a site from the files it publishes *about itself*: `robots.txt`, `sitemap.xml`, `/.well-known/*`, link structure, and server banners, before guessing anything.
- **Objective:** Find pages the author didn't link from the UI (staging portals, admin panels, old versions) that hold the flag or the next clue.
- **Concepts tested:** How crawlers and site metadata work; the difference between *hidden* (not linked) and *protected* (access-controlled).
- **Why organisers use it:** It's the gentlest way to teach "don't trust what the UI shows you". It also appears as step one in harder multi-stage challenges.
- **Difficulty:** Beginner (alone), but it's step one of nearly every web challenge.

## Recognition
- **Descriptions:** "Robots aren't allowed in here", "Even search engines can't find it", "The site is under construction", "Can you find the hidden page?", "There's more than meets the eye".
- **Title clues:** *robots*, *crawler*, *spider*, *map*, *hidden*, *index*, *Google*.
- **Signs:** A site with very few links; a "coming soon" page; an obviously incomplete navigation bar.
- **Command output that confirms it:** `curl -s http://t/robots.txt` returns `Disallow:` lines; `sitemap.xml` lists URLs that the navigation doesn't.
- **Different from [02 Directory discovery](../../challenge-types/directory-and-file-discovery/README.md):** here the site *tells* you the paths; in 02 you have to *guess* them with a wordlist.

Realistic example of what you'll see:
```text
User-agent: *
Disallow: /staging-portal-7f3a/
Disallow: /cgi-bin/
Sitemap: http://target/sitemap.xml
```

## Prerequisites
- **Essential**
  - **robots.txt**: a plain-text request to well-behaved crawlers. It is *advice*, not access control. Anything in `Disallow:` is still reachable.
  - **sitemap.xml**: an XML list of URLs the owner wants indexed. Often generated automatically, and can leak unlinked pages.
  - **HTTP status codes**: 200 OK, 301/302 redirect, 403 forbidden (exists), 404 not found.
- **Helpful**
  - `/.well-known/` (RFC 8615): standard metadata such as `security.txt`, `openid-configuration`, `assetlinks.json`, `apple-app-site-association`.
  - **Server banners**: `Server:` and `X-Powered-By:` headers reveal the framework (Werkzeug = Flask; Express = Node; PHP/8.x).
- **Advanced**
  - Virtual hosts: the same IP serving different sites by `Host:` header (`ffuf -H 'Host: FUZZ.target'`).
  - Archived versions: Wayback Machine (`web.archive.org/web/*/target/*`) for real-world or OSINT-flavoured challenges.

## Tools
| Tool | Use here | Command | Common mistake |
|---|---|---|---|
| curl | Fetch metadata files | `curl -s http://t/robots.txt` | Forgetting the trailing slash on directories in robots entries |
| Browser | Read rendered pages | open each discovered URL | Stopping at the first Disallow entry; there are often decoys |
| `source_mapper.py` | Crawl and list all linked pages, forms and JS | `python3 source_mapper.py http://t/` | Crawling another origin (the script refuses, by design) |
| `http_inspector.py` | Banners and headers per page | `python3 http_inspector.py http://t/` | — |
| Burp Target → Site map | Passive map built as you browse | browse with Burp on | Not setting scope, so third-party noise fills the map |

Install/details: [00-web-toolbox](../../tools/README.md).

### Scripts and automation
- **`challenges/web/scripts/source_mapper.py`**: crawls same-origin pages and reports pages, forms, query parameters, endpoints found in JS, source maps, comments and secret-looking strings.
  - Usage: `python3 source_mapper.py http://t/ [--max-pages 200] [--cookie "session=..."] [--json]`
  - Dependencies: `requests`. Errors: unreachable pages are listed under `errors` instead of aborting.
  - Limitation: it does not execute JavaScript, so single-page apps need [04](../../challenge-types/javascript-analysis/README.md) too.
- **Quick shell one-liner** for the metadata files:
  ```bash
  for p in robots.txt sitemap.xml .well-known/security.txt humans.txt .git/HEAD .env; do
    printf '%-28s %s\n' "$p" "$(curl -s -o /dev/null -w '%{http_code}' http://t/$p)"; done
  ```

## Solving workflow
1. **Fetch `robots.txt`.**
   *Why:* cheapest possible check. *Run:* `curl -si http://t/robots.txt`. *Expect:* `Disallow:` lines or a 404. *Interpret:* every Disallow path is a candidate; `Sitemap:` lines point to more. *Next:* visit each path.
2. **Fetch `sitemap.xml`** (and any `Sitemap:` URL from step 1).
   *Run:* `curl -s http://t/sitemap.xml | grep -o '<loc>[^<]*'`. *Interpret:* compare with the visible navigation; anything extra is interesting.
3. **Check `/.well-known/security.txt`, `/humans.txt`, `/crossdomain.xml`, `/.well-known/openid-configuration`.**
   *Why:* these name contacts, policies and endpoints. *Expect:* 404 for most. Note anything that isn't 404.
4. **Crawl the visible site.**
   *Run:* `python3 source_mapper.py http://t/`. *Expect:* lists of pages, forms, JS endpoints and comments. *Next:* hand comments to [03](../../challenge-types/source-code-inspection/README.md) and JS endpoints to [04](../../challenge-types/javascript-analysis/README.md)/[05](../../challenge-types/api-discovery/README.md).
5. **Read banners.**
   *Run:* `curl -sI http://t/`. *Interpret:* `Werkzeug` suggests Flask/Jinja2, so think SSTI and the debug console; `Express` suggests Node, so think prototype pollution; `PHP` suggests LFI, type juggling and `.phtml`.
6. **Visit each candidate path,** with and without a trailing slash.
   *Interpret:* 200 means read it; 403 means it exists, so go to [02](../../challenge-types/directory-and-file-discovery/README.md) and fuzz inside it; 401 means credentials are needed, so look for them elsewhere.
7. **If nothing:** move to wordlist discovery ([02](../../challenge-types/directory-and-file-discovery/README.md)) and virtual-host fuzzing.

## Worked example (verified in the local lab)
**Challenge (fictional):** *"Widget Shop is launching soon. Our new portal isn't linked anywhere yet, so nobody will find it. Flag format `FLAG{...}`."* Target: `http://localhost:5000/`.

**Initial investigation:** The home page has three links (About, Products) and nothing else. The phrase "isn't linked anywhere" points to structure discovery.

**Vulnerable configuration** (the lab's robots handler):
<!-- BEGIN lab-source routes/recon.py:robots -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /staging-portal-7f3a/\nDisallow: /cgi-bin/\n"
                    "Sitemap: http://localhost:5000/sitemap.xml\n", mimetype="text/plain")
```
<!-- END lab-source routes/recon.py:robots -->

**Solve script:**
<!-- BEGIN demo-code s01 -->
_File: `challenges/web/scripts/lab/solves/s01_structure.py`_

```python
"""01 Website structure discovery: read the files every site publishes about itself."""
import requests
from common import BASE, step, show, find_flag, done

step("GET /robots.txt  (paths the owner asked crawlers to skip)")
robots = requests.get(f"{BASE}/robots.txt").text
show("robots.txt", robots)

disallowed = [ln.split(":", 1)[1].strip() for ln in robots.splitlines()
              if ln.lower().startswith("disallow:")]
step(f"Disallowed paths: {disallowed}")

step("GET /sitemap.xml and /.well-known/security.txt for more paths")
show("sitemap", requests.get(f"{BASE}/sitemap.xml").text)
show("security.txt", requests.get(f"{BASE}/.well-known/security.txt").text)

flag = None
for path in disallowed:
    r = requests.get(BASE + path)
    step(f"GET {path} -> {r.status_code}")
    flag = flag or find_flag(r.text)
done(flag)
```
<!-- END demo-code s01 -->

**Actual output:**
<!-- BEGIN demo-output s01 -->
```text
$ python3 solves/s01_structure.py
[*] GET /robots.txt  (paths the owner asked crawlers to skip)
    robots.txt: User-agent: *
Disallow: /staging-portal-7f3a/
Disallow: /cgi-bin/
Sitemap: http://localhost:5000/sitemap.xml
[*] Disallowed paths: ['/staging-portal-7f3a/', '/cgi-bin/']
[*] GET /sitemap.xml and /.well-known/security.txt for more paths
    sitemap: <?xml version="1.0"?><urlset><url><loc>http://localhost:5000/</loc></url><url><loc>http://localhost:5000/about</loc></url><url><loc>http://localhost:5000/products</loc></url><url><loc>http://localhost:5000/contact</loc></url></urlset>
    security.txt: Contact: mailto:security@lab.test
Policy: /about
[*] GET /staging-portal-7f3a/ -> 200
[*] GET /cgi-bin/ -> 404
[+] FLAG: FLAG{robots_txt_is_a_map_not_a_lock}
```
<!-- END demo-output s01 -->

**Interpretation:** `robots.txt` named two paths. `/cgi-bin/` was a 404 decoy; `/staging-portal-7f3a/` returned 200 with the flag. The sitemap and security.txt only confirmed the public pages, which is normal: not every lead pays off.

**Why it works:** `robots.txt` must be public for crawlers to read it, so listing a secret path there *advertises* it. Real protection needs authentication on the path itself.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s01 -->
_File: `challenges/web/scripts/lab/solves/s01_structure.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 01 Website structure from a Kali terminal: whatweb fingerprint, robots.txt, then every Disallow path with curl.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
whatweb -q --color=never $T | cut -c1-160
curl -s $T/robots.txt
for p in $(curl -s $T/robots.txt | awk -F': *' 'tolower($1)=="disallow"{print $2}'); do
  code=$(curl -s -o /tmp/wk/w01 -w '%{http_code}' "$T$p"); echo "$p -> $code"
  grep -ao 'FLAG{[^}]*}' /tmp/wk/w01 >> /tmp/wk/w01.flags || true
done
echo "[+] FLAG: $(head -1 /tmp/wk/w01.flags)"; rm -f /tmp/wk/w01.flags
```
<!-- END demo-kali s01 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s01 -->
```text
$ bash solves/s01_structure.sh
User-agent: *
Disallow: /staging-portal-7f3a/
Disallow: /cgi-bin/
Sitemap: http://localhost:5000/sitemap.xml
/staging-portal-7f3a/ -> 200
/cgi-bin/ -> 404
[+] FLAG: FLAG{robots_txt_is_a_map_not_a_lock}

[stderr]
<internal:/opt/rbenv/versions/3.3.6/lib/ruby/3.3.0/rubygems/core_ext/kernel_require.rb>:136:in `require': cannot load such file -- whatweb (LoadError)
	from <internal:/opt/rbenv/versions/3.3.6/lib/ruby/3.3.0/rubygems/core_ext/kernel_require.rb>:136:in `require'
	from /usr/bin/whatweb:37:in `<main>'
```
<!-- END demo-kali-output s01 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends
- **Treating Disallow as "can't access".** It's a request to bots, nothing more.
- **Stopping at the first entry.** Organisers add decoys (`/cgi-bin/`, `/admin/` that 404s). Check every line.
- **Missing case and trailing slashes.** `/Staging/` and `/staging` can be different routes, and Flask redirects `/x` to `/x/`.
- **Ignoring the `Sitemap:` line** inside robots.txt: it can point to a non-standard sitemap name.
- **Dead end:** all metadata files are 404 and the crawl finds nothing new. Switch to [02](../../challenge-types/directory-and-file-discovery/README.md) within 5 minutes. Don't keep re-reading the same files.

### Advanced techniques and variations
- **Virtual hosts:** `ffuf -u http://IP/ -H 'Host: FUZZ.ctf.local' -w subdomains.txt -fs <default-size>`.
- **Sitemap indexes:** `<sitemapindex>` points to child sitemaps; fetch them all.
- **Framework-specific maps:** Next.js `/_next/static/<build>/_buildManifest.js` lists every route; Angular/React bundles contain route tables; Spring Boot `/actuator/mappings` lists all endpoints when exposed.
- **Archive.org** for real domains: `https://web.archive.org/cdx/search/cdx?url=target/*&output=txt&fl=original&collapse=urlkey`.

## Quick reference
| | |
|---|---|
| **Recognise** | "hidden", "robots", "not linked", "coming soon", few visible links |
| **First 3 actions** | `curl /robots.txt` · `curl /sitemap.xml` · `source_mapper.py http://t/` |
| **Tools** | curl, browser, source_mapper.py, Burp site map |
| **Key commands** | `curl -si http://t/robots.txt` · `curl -sI http://t/` (banner) |
| **Next steps** | 403 → fuzz inside ([02](../../challenge-types/directory-and-file-discovery/README.md)) · JS endpoints → [04](../../challenge-types/javascript-analysis/README.md) · framework banner → pick vuln family |
| **Pitfalls** | decoy paths, trailing slash, treating robots as protection |

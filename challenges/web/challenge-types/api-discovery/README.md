# API Discovery

> **Category:** Web · Recon · **Difficulty:** Beginner → Intermediate · **Lab demo:** `solves/s05_api.py` (verified ✔)
> **Related:** [04 JavaScript](../../challenge-types/javascript-analysis/README.md) · [35 GraphQL](../../challenge-types/graphql-vulnerabilities/README.md) · [38 API authorization](../../challenge-types/api-authorization-flaws/README.md)
> **Practice first:** exercise W05 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview
- **What:** Finding every API endpoint, version and parameter an application exposes, including undocumented, deprecated and beta ones.
- **Objective:** Reach endpoints the UI doesn't use: admin exports, debug routes, older versions without newer security checks.
- **Concepts:** REST conventions, API versioning, OpenAPI/Swagger specs, HTTP verbs, response-driven enumeration.
- **Why organisers use it:** Real breaches often come from forgotten API versions (OWASP API9: improper inventory management).
- **Difficulty:** Beginner (spec file exposed) to Intermediate (endpoints inferred from patterns and error messages).

## Recognition
- **Descriptions:** "We're migrating to v2", "The mobile app uses a different API", "Beta features are hidden", "Documentation is for internal use only".
- **Title clues:** *API*, *v2*, *beta*, *legacy*, *swagger*, *docs*, *endpoint*, *REST*.
- **Signals:** JSON responses; URLs containing `/api/`, `/v1/`, `/rest/`, `/graphql`; JS that calls `fetch('/api/...')`; response fields like `"version"`, `"supported_versions"`, `"links"`, `"_links"`.
- **Typical spec paths:** `/openapi.json`, `/swagger.json`, `/swagger-ui/`, `/api-docs`, `/v2/api-docs`, `/v3/api-docs`, `/api/swagger.yaml`, `/docs` (FastAPI), `/redoc`, `/graphql` (introspection).

## Prerequisites
- **Essential**
  - **REST shape:** `GET /api/v1/users` (list), `GET /api/v1/users/7` (one), `POST` (create), `PUT/PATCH` (update), `DELETE`.
  - **OpenAPI/Swagger:** a JSON/YAML spec listing paths, parameters and auth. If it's exposed, you have the map.
  - **Versioning:** `/v1/` vs `/v2/`, `Accept: application/vnd.app.v2+json`, `?version=2`, `X-API-Version`.
- **Helpful**
  - Error-driven discovery: `405 Method Not Allowed` (the path exists), `400 missing parameter 'id'` (names the parameter).
  - Framework defaults: Spring `/actuator/*`, Django REST `/api/` (browsable), FastAPI `/docs` and `/openapi.json`, Rails `.json` suffix.
- **Advanced**
  - Mobile app reversing (APK → JADX) for API base URLs and keys.
  - Parameter mining (Arjun, ffuf `?FUZZ=1`), content-type switching (JSON ↔ XML → [22](../../challenge-types/xml-external-entity-injection/README.md)).

## Tools
| Tool | Use here | Command | Mistake |
|---|---|---|---|
| curl / requests | Probe paths and verbs | `curl -s http://t/openapi.json \| jq '.paths\|keys'` | Testing only GET |
| ffuf | Endpoint brute force | `ffuf -u http://t/api/FUZZ -w seclists/Discovery/Web-Content/api/api-endpoints.txt -mc all -fc 404` | Forgetting version prefixes |
| Postman / Swagger UI | Load the spec and click through | import openapi.json | Trusting it as complete |
| `source_mapper.py` | Endpoints referenced in JS | `python3 source_mapper.py http://t/` | — |
| jq | Navigate JSON | `jq '.paths \| keys[]'` | — |
| Arjun | Hidden parameters | `arjun -u http://t/api/v1/item` | Rate limits |

### Scripts and automation
- **`web/source_mapper.py`** collects JS-referenced endpoints.
- **`web/response_analyzer.py`** compares responses for verb or parameter variations, e.g.
  `python3 response_analyzer.py "http://t/api/FUZZ/" -p v1 -p v2 -p v2-beta -p beta -p internal`
  marks which versions change status or length versus the baseline.
- **Verb sweep one-liner:**
  ```bash
  for m in GET POST PUT PATCH DELETE OPTIONS; do echo "$m $(curl -s -o /dev/null -w '%{http_code}' -X $m http://t/api/v1/users)"; done
  ```

## Solving workflow
1. **Probe spec locations** (list in B). *Expect:* one 200 is enough. *Interpret:* read every path, parameter and security scheme.
2. **Harvest endpoints from JS** ([04](../../challenge-types/javascript-analysis/README.md)) and from responses (`links`, `next`, `href`).
3. **Call every endpoint you know** and read responses carefully: fields like `supported_versions`, `debug`, `internal` and `deprecated` are hints.
4. **Walk the version space.** If `v1` exists, try `v0`, `v2`, `v2-beta`, `beta`, `internal`, `dev`, `legacy`. Try each version's root (`/api/v2/`) because some frameworks list routes there.
5. **Try every verb on known paths:** `OPTIONS` (the `Allow` header), `POST`, `PUT`, `PATCH`, `DELETE`. A 405 vs 404 tells you the path exists.
6. **Fuzz names under each version prefix** with an API wordlist (`admin`, `export`, `debug`, `users`, `config`, `internal`, `health`, `metrics`).
7. **For each new endpoint,** check authorization: does it need a token? Does it check *whose* data? (→ [26](../../challenge-types/idor/README.md), [38](../../challenge-types/api-authorization-flaws/README.md)).

## Worked example (verified in the local lab)
**Challenge (fictional):** *"Our Shop API is fully documented, and there's nothing undocumented in production."* Target: `http://localhost:5000`.

**Vulnerable code:** a beta version never removed from production:
<!-- BEGIN lab-source routes/recon.py:status_api -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/api/v1/status")
def status_api():
    return {"status": "ok", "supported_versions": ["v1", "v2-beta"]}
```
<!-- END lab-source routes/recon.py:status_api -->
<!-- BEGIN lab-source routes/recon.py:v2_root -->
_Vulnerable code: `challenges/web/scripts/lab/routes/recon.py`_

```python
@bp.get("/api/v2-beta/")
def v2_root():
    return {"endpoints": ["/api/v2-beta/products", "/api/v2-beta/admin/export"]}
```
<!-- END lab-source routes/recon.py:v2_root -->

**Solve script:**
<!-- BEGIN demo-code s05 -->
_File: `challenges/web/scripts/lab/solves/s05_api.py`_

```python
"""05 API discovery: spec files, version hints, and the undocumented version's index."""
import requests
from common import BASE, step, show, find_flag, done

step("Common spec locations")
for p in ["/openapi.json", "/swagger.json", "/api/docs", "/v2/api-docs"]:
    r = requests.get(BASE + p)
    print(f"    {p} -> {r.status_code}")
spec = requests.get(f"{BASE}/openapi.json").json()
show("documented paths", list(spec["paths"]))

step("Call every documented endpoint and read the responses for hints")
for p in spec["paths"]:
    show(p, requests.get(BASE + p).text)

status = requests.get(f"{BASE}/api/v1/status").json()
step(f"status lists versions {status['supported_versions']}; try each version root")
flag = None
for v in status["supported_versions"]:
    r = requests.get(f"{BASE}/api/{v}/")
    print(f"    /api/{v}/ -> {r.status_code}")
    if r.ok:
        show("index", r.text)
        for ep in r.json().get("endpoints", []):
            rr = requests.get(BASE + ep)
            print(f"    {ep} -> {rr.status_code}")
            flag = flag or find_flag(rr.text)
done(flag)
```
<!-- END demo-code s05 -->

**Actual output:**
<!-- BEGIN demo-output s05 -->
```text
$ python3 solves/s05_api.py
[*] Common spec locations
    /openapi.json -> 200
    /swagger.json -> 404
    /api/docs -> 404
    /v2/api-docs -> 404
    documented paths: ['/api/v1/products', '/api/v1/status']
[*] Call every documented endpoint and read the responses for hints
    /api/v1/products: {"products":[{"id":1,"name":"widget"}]}
    /api/v1/status: {"status":"ok","supported_versions":["v1","v2-beta"]}
[*] status lists versions ['v1', 'v2-beta']; try each version root
    /api/v1/ -> 404
    /api/v2-beta/ -> 200
    index: {"endpoints":["/api/v2-beta/products","/api/v2-beta/admin/export"]}
    /api/v2-beta/products -> 404
    /api/v2-beta/admin/export -> 200
[+] FLAG: FLAG{undocumented_is_not_unreachable}
```
<!-- END demo-output s05 -->

**Interpretation:** The spec only documented two v1 paths. Calling the documented `/api/v1/status` leaked `"supported_versions": ["v1","v2-beta"]`. The v2-beta root listed its endpoints, including `admin/export`, which had no authentication and returned the flag. Note `/api/v2-beta/products` → 404: listed endpoints aren't always implemented, so test each one.

**Why it works:** Documentation is not an inventory. Every route that's deployed is reachable whether or not it's documented.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s05 -->
_File: `challenges/web/scripts/lab/solves/s05_api.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 05 API discovery from a Kali terminal: spec with curl | jq, version hint, walk the hidden version's endpoints.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
T=http://localhost:5000
curl -s $T/openapi.json | jq -r '.paths | keys[]'
curl -s $T/api/v1/status | jq -c .
for v in $(curl -s $T/api/v1/status | jq -r '.supported_versions[]'); do
  for ep in $(curl -s "$T/api/$v/" | jq -r '.endpoints[]?' 2>/dev/null); do
    echo "[*] $ep"; curl -s "$T$ep" >> /tmp/wk/w05
  done
done
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w05 | head -1)"; rm -f /tmp/wk/w05
```
<!-- END demo-kali s05 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s05 -->
```text
$ bash solves/s05_api.sh
/api/v1/products
/api/v1/status
{"status":"ok","supported_versions":["v1","v2-beta"]}
[*] /api/v2-beta/products
[*] /api/v2-beta/admin/export
[+] FLAG: FLAG{undocumented_is_not_unreachable}
```
<!-- END demo-kali-output s05 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends
- **Trusting the spec as complete.** Specs are often generated from a subset of routes.
- **GET only.** A 404 on GET can be a 405 or 200 on POST.
- **Missing the trailing slash or `.json` suffix** (Rails/Django variants).
- **Content-Type:** some APIs ignore bodies without `Content-Type: application/json`.
- **Dead end:** spec, JS and version walks exhausted. Fuzz with a bigger API wordlist, then switch to auth bugs on the endpoints you do have.

### Advanced techniques and variations
- **Spec diffing:** compare `/v1` and `/v2` specs; fields added to v2 may be accepted by v1 too (mass assignment, [38](../../challenge-types/api-authorization-flaws/README.md)).
- **Method override headers:** `X-HTTP-Method-Override: DELETE` on POST, `_method=PUT` in forms.
- **Mobile APIs:** often a separate host (`api.`, `m.`) with weaker checks.
- **Actuator/metrics endpoints:** `/actuator/env`, `/actuator/heapdump` (Spring) leak secrets.

## Quick reference
| | |
|---|---|
| **Recognise** | JSON responses, `/api/`, "v2", "beta", "documented" |
| **First 3 actions** | spec paths (`/openapi.json`, `/swagger.json`, `/docs`) · JS endpoints · read every response for versions/links |
| **Tools** | curl+jq, ffuf + api wordlist, source_mapper.py, Postman |
| **Key commands** | `curl -s t/openapi.json \| jq '.paths\|keys'` · `ffuf -u t/api/FUZZ -w api-endpoints.txt -fc 404` |
| **Next steps** | authz per endpoint → [26](../../challenge-types/idor/README.md)/[38](../../challenge-types/api-authorization-flaws/README.md) · GraphQL → [35](../../challenge-types/graphql-vulnerabilities/README.md) |
| **Pitfalls** | spec ≠ inventory, GET-only, no Content-Type |

# Web scripts

Tested helpers for web challenges (need `requests`: `pip install -r challenges/web/scripts/requirements.txt`). Tested against the local lab by `challenges/shared/scripts/tests/run_tests.py --lab challenges/web/scripts/lab` (28/28 with the shared tools; see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)).

## Scripts
| Script | Purpose | Example |
|---|---|---|
| `http_inspector.py` | One-URL first look: status/redirects, interesting and missing security headers, cookies with attributes **and auto-decoding** (base64 JSON, JWT, Flask, pickle, PHP serialized, block-cipher-sized hex), comments, hidden inputs, forms, scripts, flags | `python3 challenges/web/scripts/http_inspector.py http://t/ -H 'Cookie: a=b'` |
| `directory_enum_helper.py` | Content discovery with soft-404 calibration, 401/403 recursion, extension list, backup-variant pass | `python3 challenges/web/scripts/directory_enum_helper.py http://t/ -w list.txt -x .bak --depth 2` |
| `response_analyzer.py` | Payload list into one `FUZZ` point; marks STATUS/LEN/SLOW/ERR:SQL/template/path/xml/REFL against a baseline | `python3 challenges/web/scripts/response_analyzer.py "http://t/?q=FUZZ" -P payloads.txt` |
| `blind_extractor.py` | Boolean or time-based blind extraction with binary search (length + chars); sqlite/mysql/postgres/mssql | `python3 challenges/web/scripts/blind_extractor.py "http://t/?u=a' AND ({COND})-- -" --expr "(SELECT pw FROM users)" --true-if-contains Welcome` |
| `jwt_inspector.py` | JWT decode with warnings, HMAC crack, forge (HS256/384/512, alg=none) | `python3 challenges/web/scripts/jwt_inspector.py forge T --set role=admin --secret s` |
| `source_mapper.py` | Same-origin crawler: pages, forms, params, JS endpoints, source maps, comments, secrets | `python3 challenges/web/scripts/source_mapper.py http://t/ --json` |
| `git_dumper.py` | Rebuild a repo from exposed `/.git/` (fixed files → packs → loose-object walk → checkout) | `python3 challenges/web/scripts/git_dumper.py http://t/.git/ out/` |


## Local lab
[`lab/`](lab/): intentionally vulnerable services for all 42 web types, the reference solves (verified 42/42, see [lab/RESULTS.md](lab/RESULTS.md)) and the learner-facing [practice exercises](lab/EXERCISES.md).

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.

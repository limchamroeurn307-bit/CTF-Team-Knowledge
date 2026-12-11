# Scripts

Small, modular, tested Python 3 scripts for repetitive CTF work. Each script has `--help`, validates its input, and never executes challenge files or contacts systems you didn't name.

```bash
pip install -r scripts/requirements.txt            # only `requests` (for web/); shared/ is stdlib-only
python3 scripts/tests/run_tests.py                 # test shared tools
python3 scripts/tests/run_tests.py --lab scripts/labs/web-lab   # also test web tools against the local lab
```
Latest results: [tests/TEST_RESULTS.md](tests/TEST_RESULTS.md).

## Layout
| Folder | Contents | Status |
|---|---|---|
| `shared/` | category-independent helpers | **5 scripts, tested** |
| `web/` | web helpers | **7 scripts, tested against the lab** |
| `labs/web-lab/` | local vulnerable web lab + 42 reference solves (answers to the web exercises) | **42/42 PASS** |
| `labs/crypto-lab/` | local crypto lab (artifact generators + TCP oracles + solves) | **in progress** |
| `maintenance/` | `qa_check.py` (links/anchors/code/labs), `build_docs.py` (regenerates the two Google Docs) | used before each commit |
| `tests/` | `run_tests.py` + latest `TEST_RESULTS.md` | 28/28 |

Category folders (`crypto/`, `pwn/` …) are added only when they contain a real, tested script.

## shared/
| Script | Purpose | Example |
|---|---|---|
| `file_triage.py` | Real file type from magic bytes (≈40 signatures, no `file` needed), extension mismatch, entropy, embedded signatures, data after PNG IEND / JPEG FFD9, encrypted-ZIP flag, flag-like strings, next-step hint | `python3 shared/file_triage.py chall.bin` · `-r dir/` · `--json` |
| `flag_search.py` | Find a flag prefix plain, UTF-16, reversed, hex, base64 (all alignments), base32, URL-encoded, ROT-N, and (with `--xor`) single-byte XOR | `python3 shared/flag_search.py -p FLAG dump.bin --xor` |
| `hash_identifier.py` | Hash format → candidates with hashcat mode and john format; optional wordlist crack for fast unsalted types | `python3 shared/hash_identifier.py <hash> -w words.txt` |
| `strings_analyzer.py` | ASCII + UTF-16 strings bucketed into URLs, IPs, paths, base64/hex, format strings, crypto, dangerous calls, compiler/packer fingerprints, passwords, flags | `python3 shared/strings_analyzer.py chall --only urls,flags` |
| `encoding_detector.py` | Peel nested encodings (hex, binary, decimal, octal, base32/58/64/85, URL, HTML, unicode escapes, gzip/zlib, ROT13, reverse, Morse); rejects false decodes of plain text | `python3 shared/encoding_detector.py '<blob>'` |

## web/
| Script | Purpose | Example |
|---|---|---|
| `http_inspector.py` | One-URL first look: status/redirects, interesting and missing security headers, cookies with attributes **and auto-decoding** (base64 JSON, JWT, Flask, pickle, PHP serialized, block-cipher-sized hex), comments, hidden inputs, forms, scripts, flags | `python3 web/http_inspector.py http://t/ -H 'Cookie: a=b'` |
| `directory_enum_helper.py` | Content discovery with soft-404 calibration, 401/403 recursion, extension list, backup-variant pass | `python3 web/directory_enum_helper.py http://t/ -w list.txt -x .bak --depth 2` |
| `response_analyzer.py` | Payload list into one `FUZZ` point; marks STATUS/LEN/SLOW/ERR:SQL/template/path/xml/REFL against a baseline | `python3 web/response_analyzer.py "http://t/?q=FUZZ" -P payloads.txt` |
| `blind_extractor.py` | Boolean or time-based blind extraction with binary search (length + chars); sqlite/mysql/postgres/mssql | `python3 web/blind_extractor.py "http://t/?u=a' AND ({COND})-- -" --expr "(SELECT pw FROM users)" --true-if-contains Welcome` |
| `jwt_inspector.py` | JWT decode with warnings, HMAC crack, forge (HS256/384/512, alg=none) | `python3 web/jwt_inspector.py forge T --set role=admin --secret s` |
| `source_mapper.py` | Same-origin crawler: pages, forms, params, JS endpoints, source maps, comments, secrets | `python3 web/source_mapper.py http://t/ --json` |
| `git_dumper.py` | Rebuild a repo from exposed `/.git/` (fixed files → packs → loose-object walk → checkout) | `python3 web/git_dumper.py http://t/.git/ out/` |

## Conventions for new scripts
- Python 3.9+, `argparse`, docstring with purpose/usage, clear errors (exit code 2 for bad input).
- Standard library first; add a dependency only when it saves real work, and list it in `requirements.txt`.
- Never execute challenge files; never send traffic to a host the user didn't pass explicitly.
- **Add a test to `tests/run_tests.py`** using a real input, and only mark a script "tested" after it passes.

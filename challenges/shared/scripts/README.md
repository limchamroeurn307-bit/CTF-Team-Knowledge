# Shared scripts (used by several categories)

Small, tested, standard-library-only Python 3 helpers. Each has `--help`, validates its input, and never executes challenge files or contacts systems you didn't name. Category-specific scripts live in `challenges/<category>/scripts/`.

```bash
python3 challenges/shared/scripts/tests/run_tests.py                                   # shared + all category scripts (builds lab files in a temp dir)
python3 challenges/shared/scripts/tests/run_tests.py --lab challenges/web/scripts/lab  # + web tools against the running web lab
```
Latest results: [tests/TEST_RESULTS.md](tests/TEST_RESULTS.md) (one runner for all tested scripts, so results stay in one place).

## Scripts
| Script | Purpose | Example |
|---|---|---|
| `file_triage.py` | Real file type from magic bytes (≈40 signatures, no `file` needed), extension mismatch, entropy, embedded signatures, data after PNG IEND / JPEG FFD9, encrypted-ZIP flag, flag-like strings, next-step hint | `python3 challenges/shared/scripts/file_triage.py chall.bin` · `-r dir/` · `--json` |
| `flag_search.py` | Find a flag prefix plain, UTF-16, reversed, hex, base64 (all alignments), base32, URL-encoded, ROT-N, and (with `--xor`) single-byte XOR | `python3 challenges/shared/scripts/flag_search.py -p FLAG dump.bin --xor` |
| `hash_identifier.py` | Hash format → candidates with hashcat mode and john format; optional wordlist crack for fast unsalted types | `python3 challenges/shared/scripts/hash_identifier.py <hash> -w words.txt` |
| `strings_analyzer.py` | ASCII + UTF-16 strings bucketed into URLs, IPs, paths, base64/hex, format strings, crypto, dangerous calls, compiler/packer fingerprints, passwords, flags | `python3 challenges/shared/scripts/strings_analyzer.py chall --only urls,flags` |
| `encoding_detector.py` | Peel nested encodings (hex, binary, decimal, octal, base32/58/64/85, URL, HTML, unicode escapes, gzip/zlib, ROT13, reverse, Morse); rejects false decodes of plain text | `python3 challenges/shared/scripts/encoding_detector.py '<blob>'` |

## Lab and repository infrastructure
| File | Purpose |
|---|---|
| `lab_runner.py` | Shared runner for the category labs: builds `public/NN/` from `build.py`, starts `services.py` if present, runs `solves/`, writes `results/` + `RESULTS.md`. Each lab's `run_all.py` is two lines. |
| `labkit.py` | Helpers imported by lab solves (`step`, `show`, `find_flag`, `done`). |
| `tests/run_tests.py` | Tests every team script (shared + categories) on real inputs; writes `tests/TEST_RESULTS.md`. |
| `maintenance/qa_check.py` | Run before every commit: layout rules, required guide sections, links/anchors, Python blocks compile, worked examples match lab output, labs 100% PASS. |
| `maintenance/sync_demos.py` | Copies solve code, recorded output and vulnerable source into the guides between `<!-- BEGIN/END ... -->` markers (`--check` only reports). |
| `maintenance/gdoc_requests.py` | Builds Google Docs API requests to refresh the two Drive Docs in place. |

## Conventions for new scripts
- Python 3.9+, `argparse`, docstring with purpose/usage, clear errors (exit code 2 for bad input).
- Standard library first; add a dependency only when it saves real work, and list it in `requirements.txt`.
- Never execute challenge files; never send traffic to a host the user didn't pass explicitly.
- **Add a test to `challenges/shared/scripts/tests/run_tests.py`** using a real input (category scripts: build the input with that category's lab), and only mark a script "tested" after it passes.
- Add the script to its category's "Pick the right script" table.

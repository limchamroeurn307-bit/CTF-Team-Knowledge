# PROJECT_STATE: handover for the next session

_Last updated: 2026-12-12 (end of session 1)_

## Purpose
A permanent, expandable CTF knowledge base for a four-person team (P1 RE+Forensics, P2 Crypto, P3 PWN, P4 Web; OSINT and Misc shared): reusable technique chapters (KNOWLEDGE/), an archive of real challenges (CHALLENGES/), tested scripts (SCRIPTS/), a verified lab (LAB/), and training material (TRAINING/).

## Current status
- **Phase reached:** phases 1–10 completed **for the Web category and the shared foundation**. All other categories are at Phase 2 (taxonomy only).
- **Last completed milestone:** Web category complete with 42/42 lab demos executed; deliverables built and uploaded to Google Drive.

### Coverage (from `python3 meta/taxonomy.py coverage`)
| Category | Types | Complete (written + demo executed) | Written | Planned |
|---|---|---|---|---|
| Shared Fundamentals | 11 | 0 | 3 (01 workflow, 02 team strategy, 03 AI-assisted) | 8 |
| Web Exploitation | 42 | **42** | 0 | 0 |
| Reverse Engineering | 34 | 0 | 0 | 34 |
| Digital Forensics | 28 | 0 | 0 | 28 |
| Cryptography | 44 | 0 | 0 | 44 |
| PWN | 42 | 0 | 0 | 42 |
| OSINT | 23 | 0 | 0 | 23 |
| Misc | 23 | 0 | 0 | 23 |
| **Total** | **247** | **42** | **3** | **202** |

### Verified
- `LAB/web-lab/RESULTS.md`: **42/42 PASS** (last run 2026-12-11, Python 3.13, PHP 8.3, Node 22, Chrome).
- `SCRIPTS/ctf-toolkit/tests/TEST_RESULTS.md`: **28/28 checks pass** (shared + web tools against the lab).
- `meta/qa_check.py`: OK (43 chapters with A–J, 103 Python blocks compile, all relative links resolve).
- Tracker XLSX: 2,382 formulas, 0 errors (LibreOffice recalc); example rows spot-checked.
- Handbook DOCX rendered to PDF (217 pages) and inspected visually; cheat-sheet PDF (13 pages) inspected.

### Not verified / limitations
- Section G code **snippets** are syntax-checked only; the F demos and toolkit scripts are executed.
- Handbook diagrams are text diagrams (ASCII), not images.
- Exercises reuse the lab scenarios that the chapters also solve (students must avoid reading section F first). New variant exercises are not built yet.
- Team-reported challenges (CNCC-2026, auppCTF) have **no records** yet: there's no material in the repo to build them from.

## Repository map
See README.md. Key generated files: `KNOWLEDGE/INDEX.md` (taxonomy), `meta/status.json` (per-chapter status), `LAB/web-lab/results/` (verbatim demo output).

## Storage
- **GitHub:** **not connected** (no GitHub account linked to the session). The repository exists locally with commits (see STORAGE_AND_SYNC_LOG.md). The full repo including `.git` is delivered as `CTF-Team-Knowledge-repo.zip`.
- **Google Drive:** folder **CTF Team Preparation** created and populated (4 Google Docs + 4 files); links in STORAGE_AND_SYNC_LOG.md.

## Blockers
1. GitHub access: link a GitHub account in claude.ai settings (or push manually; commands in STORAGE_AND_SYNC_LOG.md).
2. Past challenge material: notes and artifacts for IndigoNotes, angrybird, the PCAP/stego challenge, the cyclist OSINT challenge, the pip-package challenge and the hash/impostor puzzle.

## Exact next actions (in order)
1. **Push to GitHub** (private repo `CTF-Team-Knowledge`); record the URL and commit in STORAGE_AND_SYNC_LOG.md.
2. **Next category: Cryptography** (P2; weakest existing coverage). Build `LAB/crypto-lab/` with SageMath-free Python solves first (classical → encodings → RSA family), then 44 chapters with the same sync/QA pipeline, plus `SCRIPTS/ctf-toolkit/crypto/` (xor_solver, rsa_analyzer, classical_cipher_solver, modular_arithmetic, frequency_analyzer) with tests.
3. Then PWN (needs gcc toy binaries + pwntools; gdb is present, checksec/ROPgadget must be installed), then Reverse Engineering + Forensics, then OSINT and Misc.
4. Remaining Shared Fundamentals 04–11.
5. Archive the six team-reported challenges once material is supplied (CHALLENGES/README.md workflow).
6. Re-run `python3 meta/build_deliverables.py` and `python3 meta/build_tracker.py`, then **update the existing Drive files** (don't create duplicates; IDs are in the storage log).

## Session-start checklist (for humans and AI)
Read README.md → this file → STORAGE_AND_SYNC_LOG.md → `KNOWLEDGE/INDEX.md` → `CHALLENGES/CHALLENGE_INDEX.md`. Run `python3 meta/qa_check.py` and `python3 LAB/web-lab/run_all.py` to confirm a healthy baseline before adding anything.

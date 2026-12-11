# PROJECT_STATE

_Last updated: 2026-12-12 (session 2: restructure to the revised spec)_

New session: read [README.md](README.md), this file and [KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md) first, then do the **next action** below.

## Status
| Area | State |
|---|---|
| Structure | ✅ Matches the revised spec: `README`, `PROJECT_STATE`, `CHALLENGE_TEMPLATE`, `KNOWLEDGE_INDEX`, `knowledge/`, `challenges/` (created with the first record), `scripts/` |
| `knowledge/fundamentals.md` | ✅ written (workflow, team play, AI rules, training, core tools, glossary) |
| `knowledge/web.md` | ✅ complete: 42 types in compact form + 42 exercises (answers = lab solve scripts) |
| `knowledge/crypto.md` | 🔄 not yet written; lab in progress (below) |
| pwn / reverse-engineering / forensics / osint / misc | ⏳ planned (type lists in KNOWLEDGE_INDEX) |
| Challenge archive | ⏳ 0 records. 6 team-reported challenges are listed in KNOWLEDGE_INDEX, awaiting notes/files |

## In progress
- **Crypto lab** `scripts/labs/crypto-lab`: generators + oracles for all 44 types exist; solves **01–15 written, 15/15 PASS** (s14 fixed this session: choose the shortest near-best key size). Solves 16–44 still to write.

## Session 2 changes
- Folded the old layout into the spec's minimal layout. Removed `KNOWLEDGE/` (43 long chapters), `TRAINING/`, `TEMPLATES/`, `CHALLENGES/`, `meta/`, `CHANGELOG.md`, `GAP_ANALYSIS.md`, `STORAGE_AND_SYNC_LOG.md`, `PROJECT_COMPLETION_REPORT.md`. Their content is condensed into `knowledge/web.md` + `knowledge/fundamentals.md` and stays available in git history (commit `239debd`).
- Moved: `SCRIPTS/ctf-toolkit/*` → `scripts/`; `LAB/web-lab` → `scripts/labs/web-lab`; crypto lab → `scripts/labs/crypto-lab` (now committed, WIP); `qa_check.py`, `make_reference_docx.js`, `build_docs.py` → `scripts/maintenance/`.
- New: `README.md`, `KNOWLEDGE_INDEX.md`, `CHALLENGE_TEMPLATE.md` (new path + status scheme), `knowledge/fundamentals.md`, `knowledge/web.md`, `scripts/labs/crypto-lab/README.md`.
- Rewritten: `scripts/maintenance/qa_check.py` (new layout), `scripts/maintenance/build_docs.py` (builds only the two Drive Docs), `.gitignore`, path references in the scripts/lab READMEs and tests.

## Tests (2026-12-12)
| Check | Result |
|---|---|
| `python3 scripts/labs/web-lab/run_all.py` (from the new path) | **42/42 PASS** |
| `python3 scripts/tests/run_tests.py --lab scripts/labs/web-lab` | **28/28 PASS** |
| `python3 scripts/labs/crypto-lab/run_all.py` | **15/15 PASS** (of 44 planned) |
| `python3 scripts/maintenance/qa_check.py` | **OK**: 10 Markdown files, 117 links (55 anchors), 42 guide sections, each citing an existing solve script |
| `build_docs.py` → rendered to PDF and inspected | Handbook 18 pages, Archive 4 pages; tables and code render correctly |

## Sync status
- **GitHub** (private) `limchamroeurn307-bit/CTF-Team-Knowledge`, branch `main`: session 1 ended at `239debd`. The session 2 commit and its verification are recorded under "Sync log" below.
- **Google Drive** folder *CTF Team Preparation*: target state is two Google Docs, *CTF Preparation Handbook* and *CTF Challenge Archive*, updated in place from `dist/` (see "Sync log").

## Sync log
_(filled in after push/upload; only verified operations are listed)_

## Next action
**Write crypto solves s16–s44 in `scripts/labs/crypto-lab` until `run_all.py` shows 44/44 PASS, then write `knowledge/crypto.md` in the same compact format as `web.md`.**

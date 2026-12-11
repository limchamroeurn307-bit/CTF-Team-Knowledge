# PROJECT_STATE

_Last updated: 2026-12-12 (session 3: restructure to the category → challenge type → challenge layout)_

New session: read [README.md](README.md), this file and [KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md) first, then do the **next action** below.

## Status
| Category | Type guides | Tools / scripts | Real challenges | State |
|---|---|---|---|---|
| web | 42 (all required sections; worked examples copied from the verified lab run) | `tools/README.md`; 7 tested scripts; lab 42/42; `EXERCISES.md` (42) | 0 | ✅ complete |
| cryptography | 0 | lab: generators + oracles for 44 types; solves 15/44 (15/15 PASS) | 0 | 🔄 in progress |
| shared | `challenges/shared/README.md` (workflow, competition, training, AI rules, core tools) | 5 tested scripts; test runner; repo-maintenance tools | — | ✅ |
| pwn, reverse-engineering, digital-forensics, osint, misc | 0 | — | 0 | ⏳ planned (type lists in KNOWLEDGE_INDEX) |

Six team-reported challenges are listed in KNOWLEDGE_INDEX as *reported but not yet recorded*; they need the team's notes/files before records can be written.

## Gap analysis against the current spec (start of session 3)
- Layout was `knowledge/*.md` + global `scripts/`; the spec requires `challenges/<category>/{challenge-types/<type>/README.md, tools/, scripts/}` → **fixed this session**.
- Web knowledge was condensed into one file; the spec wants one README per type with Overview … Quick reference → **restored the 42 full guides from history (commit `239debd`), renamed sections to the spec's names.**
- Exercises lacked separate solutions → `EXERCISES.md` is learner-facing; solutions are the type guides' worked examples and `solves/`.
- Drive Docs duplicated whole guides → Docs become a reading layer that links to GitHub (rebuild in progress, see Sync status).
- Still missing: all categories except web; crypto guides; real challenge records.

## Session 3 changes
- Moved: web scripts → `challenges/web/scripts/`; web lab → `challenges/web/scripts/lab/`; shared scripts + tests → `challenges/shared/scripts/`; crypto lab → `challenges/cryptography/scripts/lab/`; maintenance → `challenges/shared/repo-maintenance/`; `knowledge/fundamentals.md` → `challenges/shared/README.md`.
- New: 42 `challenges/web/challenge-types/<type>/README.md`; `challenges/web/tools/README.md` (triage tables + tool notes); `challenges/web/scripts/lab/EXERCISES.md`; category script READMEs; `repo-maintenance/sync_demos.py` (keeps worked examples identical to lab code/output, `--check` mode).
- Rewritten: `README.md`, `KNOWLEDGE_INDEX.md` (category table, 42-type index, planned types, archive), `CHALLENGE_TEMPLATE.md` (new path), `qa_check.py` (layout, required sections in order, demo sync, labs), `gdoc_requests.py` (link-based Docs), `run_tests.py` paths, `.gitignore`.
- Removed: `knowledge/`, top-level `scripts/`, `build_docs.py`, `make_reference_docx.js` (DOCX export no longer needed).

## Tests (2026-12-12, after the move)
| Check | Result |
|---|---|
| `python3 challenges/web/scripts/lab/run_all.py` | **42/42 PASS** |
| `python3 challenges/shared/scripts/tests/run_tests.py --lab challenges/web/scripts/lab` | **28/28 PASS** |
| `python3 challenges/cryptography/scripts/lab/run_all.py` | **15/15 PASS** (of 44 planned) |
| `python3 challenges/shared/repo-maintenance/sync_demos.py --check` | up to date (7 guides refreshed with the latest run's output: tokens/timings differ per run) |
| `python3 challenges/shared/repo-maintenance/qa_check.py` | **OK**: 56 Markdown files, 492 links, 103 Python blocks compile, 42 type guides with all sections in order |

## Sync status
- **GitHub** (private) `limchamroeurn307-bit/CTF-Team-Knowledge`, `main`: previous verified commits `239debd` (session 1) and `413f0ed` (session 2). Session 3 commit: see Sync log.
- **Google Drive** folder *CTF Team Preparation* (`1u6OG291P2myoc9rbCJXCbNxK449clUQF`): target is two Docs, *CTF Preparation Handbook* (`1W5BoEjtd9Lt6--ZCpgXvmHtqxhWas7lYsWqvLn-NE5E`) and *CTF Challenge Archive* (`1OJ09p3E8BdO14ZUg5iqN_-CFsMu00z5WsAJK8DaeE-s`), rebuilt in place with `gdoc_requests.py`. Extras from session 1 to trash (user-approved): Competition Quick Reference, Team Training and Progress Guide, CTF_Team_Progress_Tracker.xlsx, CTF_Practice_Exercises.docx, CTF_Competition_Cheat_Sheets.pdf, CTF_Toolkit.zip.

## Sync log
_(only verified operations)_
- 2026-12-12 GitHub: commit `4524b76` (restructure) pushed to `main`; `gh api .../commits/main` returned `4524b76c2422eff5d8af5db6b4a12bf38941fd49`; repo private; `challenges/web/challenge-types` has 42 entries.
- 2026-12-12 Drive: *CTF Challenge Archive* (`1OJ09p3E8BdO14ZUg5iqN_-CFsMu00z5WsAJK8DaeE-s`) rebuilt in place with `gdoc_requests.py archive` (same link) and renamed from "CTF Challenge Archive and Index"; checked with `read_doc` outline and Drive text read.
- 2026-12-12 Drive: moved to trash (restorable for 30 days): Competition Quick Reference, Team Training and Progress Guide, CTF_Team_Progress_Tracker.xlsx, CTF_Toolkit.zip, CTF_Competition_Cheat_Sheets.pdf, CTF_Practice_Exercises.docx.
- **Not done:** *CTF Master Handbook* (`1W5BoEjtd9Lt6--ZCpgXvmHtqxhWas7lYsWqvLn-NE5E`, 217 pages) still has the session-1 content and old title. The Docs connector can't open it (`read_doc`: "service unavailable" ×3; `update_doc`: "Document not found"), most likely because of its size. Waiting for the owner's decision: replace it with a new, short Doc built by `gdoc_requests.py handbook` (new link), or update it by hand.

## Next action
**First (5 min): settle the Handbook Doc (see Sync log, "Not done").** Then: **Cryptography: write solves s16–s44 in `challenges/cryptography/scripts/lab/` until `run_all.py` shows 44/44 PASS, then create `challenges/cryptography/challenge-types/<type>/README.md` guides (same sections as web), starting with the classical/encoding/XOR types whose solves already pass.**

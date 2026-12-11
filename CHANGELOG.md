# Changelog

## 2026-12-11: Session 1: foundation + Web category
### Added
- Phase 1 gap analysis (`GAP_ANALYSIS.md`): no prior playbook, toolkit, repo or Drive folder existed; related Drive docs reviewed.
- Taxonomy of 247 challenge types (`meta/taxonomy.py`) with generated `KNOWLEDGE/INDEX.md` and status tracking.
- Templates: challenge record, writeup, competition log. Archive structure + 14-step addition workflow (`CHALLENGES/README.md`); 6 team-reported challenges listed as awaiting records.
- **Web category complete:** 42 chapters (sections A–J) + toolbox + category guide.
- **Web lab** (`LAB/web-lab`): 7 local services (Flask, PHP 8.3, Node 22, WebSocket, smuggling proxy pair, attacker box, metadata service) and a real headless-Chrome admin bot; 42 reference solves, **42/42 PASS**.
- Shared Fundamentals: 01 Universal workflow (checklist + decision tree), 02 Team competition strategy, 03 AI-assisted CTF solving (10 prompts; builds on the team's Drive guide); `KNOWLEDGE/SOLUTIONS.md` pattern library.
- Toolkit: `shared/` (5 scripts) and `web/` (7 scripts) with `tests/run_tests.py`: **28/28 checks pass**.
- Training: program and milestones (`TRAINING/README.md`), 42 web exercises with hints, separate answer key.
- QA tooling: `meta/sync_demos.py`, `meta/qa_check.py`, `meta/build_exercises.py`, `meta/build_deliverables.py`.
- Deliverables built into `dist/` (handbook DOCX, exercises DOCX, cheat-sheet PDF, tracker XLSX, toolkit ZIP).

### Fixed during verification (recorded as lessons in the chapters)
- RFI payload used `__DIR__` (resolves to the attacker URL) → recon step added.
- Prototype pollution blocked by an own property shadowing the prototype → lesson added.
- Cache poisoning: poisoned while HIT, and wrong payload path → both lessons added.
- Git dump: git refuses a `.git` without `refs/` → fixed in solve and `git_dumper.py`.
- Toolkit bugs found by tests: base64 search alignment after binary data, `strings` minimum length, gzip inside base64.

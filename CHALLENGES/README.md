# Challenge Archive: How to Add a Challenge

The archive holds **real** challenges the team attempted (competitions and practice), one folder each. General techniques live in `KNOWLEDGE/`; this folder holds case studies that link to them.

```text
CHALLENGES/
├── CHALLENGE_INDEX.md                 ← one row per challenge (search here first)
└── <year>/<Competition>/<Category>/<challenge-slug>/
    ├── writeup.md                     ← the challenge record (TEMPLATES/challenge_record_template.md)
    ├── notes.md                       ← optional raw scratch notes
    ├── scripts/                       ← challenge-specific solvers
    └── evidence/                      ← permitted artifacts/outputs (or just hashes + metadata)
```
Naming: `<Competition>` like `CNCC-2026`, `auppCTF-2026`, `practice-picoCTF`; `<Category>` exactly one of `Web PWN Reverse-Engineering Digital-Forensics Cryptography OSINT Misc`; `<challenge-slug>` lowercase-with-dashes.

## The 14-step addition workflow
1. **Identify** source, year, name, category and available files.
2. **Search for duplicates:** `grep -i "<name>" CHALLENGES/CHALLENGE_INDEX.md` and `find CHALLENGES -iname "*<slug>*"`. If it exists, **update that record** and keep its history.
3. **Inspect artifacts:** keep original filenames; record `sha256sum` for each.
4. **Identify the subtype** and its KNOWLEDGE chapter (`KNOWLEDGE/INDEX.md`).
5. **Create the record** from `TEMPLATES/challenge_record_template.md`.
6. **Document** the investigation (FACT/HYP/RESULT), commands, outputs and status.
7. **Save scripts:** challenge-specific ones in `scripts/`; reusable ones go to `SCRIPTS/ctf-toolkit/` with a test.
8. **Add the index row** to `CHALLENGE_INDEX.md`.
9. **Extract 1–3 reusable lessons.**
10. **Update the relevant KNOWLEDGE chapter** (a short note + link; never paste the writeup) and `KNOWLEDGE/SOLUTIONS.md` if it's a pattern.
11. **Toolkit:** add or update scripts only if they're useful beyond this challenge.
12. **Update** `CHANGELOG.md` and `PROJECT_STATE.md`.
13. **Commit** (`git add CHALLENGES/... && git commit -m "archive: <event> <category> <slug> (<status>)"`), then push. Sync the Google Docs archive index if available.
14. **Log** the storage result in `STORAGE_AND_SYNC_LOG.md`.

**Unsolved challenges are archived too:** clues, file metadata, hypotheses, tested approaches, outputs and the blocker, with `status: unsolved`, so the team can resume later.

## What must never be committed
Flags (write "accepted by scoreboard"), passwords, API tokens, session cookies, private keys, personal data, and competition files whose redistribution isn't allowed. When raw artifacts can't be stored, keep the filename, size, SHA-256 and a reference to the official source.

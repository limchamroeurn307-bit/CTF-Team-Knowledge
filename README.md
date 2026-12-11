# CTF-Team-Knowledge

Practical, searchable knowledge base for our four-person CTF team. It holds two things: **preparation knowledge** (type guides, tools, tested scripts) and **real challenge records** (every challenge we attempt, solved or not). Organised as category → challenge type → individual challenge. Learn once, document clearly, reuse often.

| Player | Specialty | Everyone |
|---|---|---|
| P1 | Reverse Engineering + Digital Forensics | OSINT, Linux, Python, networking, file identification, encoding, Git, writeups |
| P2 | Cryptography | |
| P3 | PWN / Binary Exploitation | |
| P4 | Web Exploitation | |

## Navigation
- **[PROJECT_STATE.md](PROJECT_STATE.md):** progress, sync status, next action. *Read first in every session.*
- **[KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md):** every type guide and every archived challenge.
- **[CHALLENGE_TEMPLATE.md](CHALLENGE_TEMPLATE.md):** format for each challenge record.
- **`challenges/<category>/`**, one per category (`osint`, `digital-forensics`, `web`, `cryptography`, `reverse-engineering`, `pwn`, `misc`):
  - `challenge-types/<type>/README.md`: guide for that type; `challenge-types/<type>/<challenge-name-event-year>/writeup.md`: a real challenge
  - `tools/README.md`: category tool notes and triage tables
  - `scripts/`: tested category scripts and the local practice lab (`scripts/lab/`, with `EXERCISES.md`)
- **[challenges/shared/](challenges/shared/README.md):** universal workflow, competition and training routine, AI rules; shared scripts; repository maintenance tools.

Folders are created when their first guide or challenge is added.

## Setup
```bash
git clone https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge && cd CTF-Team-Knowledge
pip install -r challenges/web/scripts/requirements.txt
python3 challenges/shared/scripts/tests/run_tests.py --lab challenges/web/scripts/lab   # all tested scripts
python3 challenges/web/scripts/lab/run_all.py --serve                                  # practise against the web lab
python3 challenges/shared/repo-maintenance/qa_check.py                                 # before every commit
```

## New challenge: checklist
1. Classify the category and exact type; search KNOWLEDGE_INDEX and `challenges/` for an existing record.
2. Create `challenges/<category>/challenge-types/<type>/<challenge-name-event-year>/writeup.md` from the template (plus `solve.py` / authorised `files/` only if needed).
3. Feed reusable lessons into the type `README.md`; add the row to KNOWLEDGE_INDEX; commit.

## Rules
- "Verified" means executed (see each lab's `RESULTS.md`); untested material is labelled. Never invent flags, outputs or steps.
- No passwords, tokens, private keys, personal data, real flags or unauthorised challenge files in commits. The repository is private.
- Only analyse or exploit local labs and authorised CTF targets. Never execute unknown files outside a VM.
- Google Drive folder *CTF Team Preparation* is the reading layer: **CTF Preparation Handbook** and **CTF Challenge Archive**, which link back here for details. GitHub is the source of truth.

# CTF-Team-Knowledge

Practical, searchable knowledge base for our four-person CTF team: **learn once, document clearly, reuse often, and keep every useful lesson from every challenge.**

| Player | Specialty | Shared |
|---|---|---|
| P1 | Reverse Engineering + Digital Forensics | OSINT, Linux, Python, networking, file ID, encoding, Git, writeups |
| P2 | Cryptography | same |
| P3 | PWN / Binary Exploitation | same |
| P4 | Web Exploitation | same |

## Navigation
- **[PROJECT_STATE.md](PROJECT_STATE.md):** progress, sync status, next action. *Read first in every session.*
- **[KNOWLEDGE_INDEX.md](KNOWLEDGE_INDEX.md):** category guides and the challenge archive index.
- **[knowledge/](knowledge/):** general preparation guides ([fundamentals](knowledge/fundamentals.md), [web](knowledge/web.md), …).
- **challenges/:** real challenges, as `challenges/<category>/<challenge-type>/<challenge-name-competition-year>/writeup.md` (template: [CHALLENGE_TEMPLATE.md](CHALLENGE_TEMPLATE.md)). Folders are created when the first challenge of that type is added.
- **[scripts/](scripts/):** tested reusable scripts, local practice labs (`scripts/labs/`), and maintenance tools (`scripts/maintenance/`).

## Setup
```bash
git clone https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge && cd CTF-Team-Knowledge
pip install -r scripts/requirements.txt
python3 scripts/tests/run_tests.py                               # shared tools
python3 scripts/tests/run_tests.py --lab scripts/labs/web-lab    # + web tools against the local lab
python3 scripts/labs/web-lab/run_all.py                          # re-run all verified web examples
python3 scripts/maintenance/qa_check.py                          # links, anchors, code blocks
```

## Rules
- "Verified" means actually executed (see each lab's `RESULTS.md`). Untested material is labelled.
- No passwords, tokens, private keys, personal data, real flags, or unauthorised challenge files in commits.
- The repository is private. Only attack local labs and authorised CTF targets.
- Google Drive (folder *CTF Team Preparation*) holds two readable Docs generated from this repo: **CTF Preparation Handbook** and **CTF Challenge Archive**. GitHub is the source of truth; regenerate the Docs with `scripts/maintenance/build_docs.py`.

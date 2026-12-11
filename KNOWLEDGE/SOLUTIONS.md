# Solutions Pattern Library

Format kept from the team's Drive guide *"How to Train Claude for CTF"*. Before solving, scan **Signals**; try the matching **Fastest path** first. After solving, add or update an entry. A new faster path becomes Fastest; the old one moves to Alternatives.

No flags, passwords, IPs or secrets here. Link solvers by path.

```text
### <short pattern name>
- Seen in: <CHALLENGES path or LAB demo>, <date>
- Signals: what you see that points to this pattern
- Fastest path: the shortest route that worked
- Alternatives: other routes found, tried, or worth trying
- Solver: <path>
- Speed: rough request/step count
```

## Web

### Search parameter → UNION SQLi
- Seen in: LAB/web-lab s08, 2026-12-11
- Signals: `'` → 500 with DB error (query echoed); `''` → normal
- Fastest path: column count via `UNION SELECT NULL…` → `sqlite_master` / `information_schema` → dump
- Alternatives: sqlmap `-p q --batch`; error-based extraction
- Solver: LAB/web-lab/solves/s08_sqli.py
- Speed: ~8 requests

### Yes/no endpoint → boolean blind SQLi
- Seen in: LAB/web-lab s09, 2026-12-11
- Signals: only "available/taken" style output; `AND 1=1` vs `AND 1=2` differ
- Fastest path: `blind_extractor.py` with `--true-if-contains`
- Alternatives: sqlmap `--technique=B --string=`
- Solver: SCRIPTS/ctf-toolkit/web/blind_extractor.py
- Speed: ~7 requests per character

### JWT HS256 with role claim
- Seen in: LAB/web-lab s27, 2026-12-11
- Signals: `eyJ…` Bearer token, `alg: HS256`, `role: user`
- Fastest path: `jwt_inspector.py crack` (rockyou) → `forge --set role=admin --secret S`
- Alternatives: alg=none (rejected here), kid/jku injection
- Solver: SCRIPTS/ctf-toolkit/web/jwt_inspector.py
- Speed: 3 commands

### JSON login + "no password" hint
- Seen in: LAB/web-lab s24, 2026-12-11
- Signals: JSON login body; account described as SSO-only or legacy
- Fastest path: `{"password": null}`
- Alternatives: `true`, `[]`, `{"$ne":null}` (NoSQL)
- Solver: LAB/web-lab/solves/s24_authbypass.py
- Speed: 1–6 requests

### Profile update echoes role field → mass assignment
- Seen in: LAB/web-lab s38, 2026-12-11; team-reported CNCC-2026 IndigoNotes (no record yet)
- Signals: PATCH/PUT returns the whole user object including `role`/`is_admin`
- Fastest path: send `{"role":"admin"}` to the same endpoint
- Alternatives: registration with extra fields; `$set` for Mongo
- Solver: LAB/web-lab/solves/s38_massassign.py
- Speed: 2 requests

### Exposed `/.git/`
- Seen in: LAB/web-lab s41, 2026-12-11
- Signals: `/.git/HEAD` → `ref: refs/heads/…`
- Fastest path: `git_dumper.py URL/.git/ out/` → `git log -p`
- Alternatives: git-dumper (pip), GitTools
- Solver: SCRIPTS/ctf-toolkit/web/git_dumper.py
- Speed: 1 command

## PWN
_(no entries yet)_

## Reverse Engineering
_(no entries yet: add angrybird from auppCTF when its record is written)_

## Cryptography
_(no entries yet)_

## Digital Forensics
_(no entries yet)_

## OSINT
_(no entries yet)_

## Misc
_(no entries yet)_

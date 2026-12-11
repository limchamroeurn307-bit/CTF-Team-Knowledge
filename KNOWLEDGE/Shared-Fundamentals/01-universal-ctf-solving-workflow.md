# 01. Universal CTF Solving Workflow

> **Category:** Shared Fundamentals · **Audience:** all four players · **Applies to:** every category
> **Related:** [Web category guide](../Web/README.md) · [Team competition strategy](02-team-competition-strategy.md) · [Challenge record template](../../TEMPLATES/challenge_record_template.md)

This is the process every team member follows on every challenge, whatever the category. It exists to stop the three biggest time-wasters in CTFs: **running random tools without a reason**, **forgetting what you already tried**, and **submitting a "flag" nobody verified**.

## A. Overview
- **What:** A six-stage loop (Triage → Hypotheses → Investigation → Exploitation → Verification → Documentation) with a checklist and a decision tree.
- **Objective:** Turn an unknown challenge into a ranked list of testable hypotheses within ~10 minutes, then work them in order with evidence.
- **Why it matters:** Specialists are fast inside their category; this workflow makes everyone useful *outside* it, and makes hand-overs between teammates possible.

## B. How to recognise when to (re)start the workflow
- A new challenge is opened → Stage 1.
- 20–30 minutes without new evidence → back to Stage 2 (re-rank hypotheses).
- A teammate hands you a challenge → read their record, then Stage 2.

## C. Required knowledge
- **Essential:** `file`, `strings`, `xxd`, `curl`, basic Python; how to read the challenge text closely.
- **Helpful:** each category's README "symptom → chapter" map (e.g. [Web](../Web/README.md#2-symptom--chapter-map)).
- **Terms:** *Hypothesis* = a specific, testable explanation ("the `id` parameter is SQL-injectable"). *Evidence* = an observation that supports or refutes it ("`'` → 500 with sqlite error").

## D. Tools (shared toolkit)
| Script | Stage | Purpose |
|---|---|---|
| `shared/file_triage.py` | 1 | Real type from magic bytes, extension mismatch, entropy, embedded files, trailing data, next-step hint |
| `shared/strings_analyzer.py` | 1–3 | Strings grouped into URLs, paths, crypto names, dangerous calls, compiler fingerprints, flags |
| `shared/encoding_detector.py` | 3 | Peel nested encodings layer by layer |
| `shared/flag_search.py` | 3, 5 | Find the flag prefix plain, base64, hex, UTF-16, reversed, ROT-N or XOR-ed |
| `shared/hash_identifier.py` | 3 | Hash format → hashcat mode / john format; quick wordlist check |
| `web/http_inspector.py` | 1 (web) | First look at a URL |

All tested; see [TEST_RESULTS.md](../../SCRIPTS/ctf-toolkit/tests/TEST_RESULTS.md).

## E. The six stages, step by step

### Stage 1: Initial triage (≈5 min)
1. **Read the challenge text twice.** Copy it verbatim into the challenge record. *Why:* titles and wording are deliberate hints ("robots", "time", "bobby", "padding").
2. **Write the objective in one line.** "Get the admin's note", "Recover the flag from memory.raw".
3. **Record the flag format** (`FLAG{...}`, `AUCC{...}`). It's your verification oracle later.
4. **Inventory the artifacts.** For files: `python3 file_triage.py *` (never execute unknown files on your host). For services: `nc host port` / `curl -i URL`.
5. **Identify likely categories** from artifacts plus wording (use the decision tree below).
6. **Write down known vs unknown:** what you have, what you need, and what's missing between them.

### Stage 2: Hypothesis generation (≈5 min)
1. **List 2–5 hypotheses**, each specific and testable.
2. **Rank them** by *likelihood × cheapness to test*. Cheap checks first, even if slightly less likely.
3. **For each, write the evidence that would confirm or refute it.** Example: "SQLi in `q`" is confirmed by `'` → error **and** `''` → normal.
4. **Do not run tools without a hypothesis.** "Let's try binwalk" is fine only as "binwalk will show embedded archives if H2 is true".

### Stage 3: Investigation
1. **Test the top hypothesis with the smallest experiment.** Change one variable at a time.
2. **Save every intermediate output** to the challenge folder (`evidence/`): decoded files, responses, extracted blobs. Name them meaningfully.
3. **Log each action** in the investigation table: action, output (trimmed), tag **[FACT]/[HYP]/[RESULT]**, interpretation.
4. **Automate anything you do more than twice** (scripts go in the challenge's `scripts/`; reusable ones go to the toolkit later).

### Stage 4: Exploitation / solving
1. **Follow the best-supported hypothesis**, not the most exciting one.
2. **Verify each assumption before building on it** (column count before UNION; offset before ROP; key length before XOR).
3. **When evidence contradicts the hypothesis, stop and return to Stage 2.** Don't force it.
4. **Timebox:** if 30 minutes pass with no new evidence, ask a teammate for a second opinion (5-minute pairing), or switch challenges.

### Stage 5: Flag verification
1. **Does it match the flag format exactly?** Prefix, braces, allowed characters, length.
2. **Does it make sense?** Real flags are usually readable leetspeak or a hash; random-looking strings may be an intermediate value (another encoding layer).
3. **Is it a decoy?** Organisers plant `FLAG{this_is_not_the_flag}` and fake flags in obvious places. Check the source of the string.
4. **Submit once, record the result** (accepted/rejected). Never write the flag into shared files (see [competition strategy](02-team-competition-strategy.md)).

### Stage 6: Documentation (≈10 min after the solve or at the end of the event)
1. Create/update the record from [`TEMPLATES/challenge_record_template.md`](../../TEMPLATES/challenge_record_template.md) in `CHALLENGES/<year>/<event>/<category>/<slug>/`.
2. Record the initial clues, commands, failed approaches and the working solution.
3. Save the solver script.
4. Add a row to [`CHALLENGES/CHALLENGE_INDEX.md`](../../CHALLENGES/CHALLENGE_INDEX.md).
5. Extract one or two **reusable lessons** into the relevant KNOWLEDGE chapter (summarise and link; don't paste the whole writeup).

## F. Worked demonstration (applying the workflow)
**Challenge (fictional):** *"Our intern built a product search. Rumour says there's a hidden table. Flag format FLAG{…}. http://localhost:5000/sqli/products?q=widget"*

| Stage | What the player did | Evidence |
|---|---|---|
| 1 Triage | Objective: "read the hidden table". Artifact: one URL with parameter `q`. Category: Web (URL, no files). | `curl -i` → JSON results, `Server: Werkzeug` |
| 2 Hypotheses | H1 SQLi in `q` (cheap: one quote). H2 hidden endpoint (ffuf, slower). H3 IDOR (no IDs visible, unlikely). Ranked H1 > H2 > H3. | — |
| 3 Investigation | `q='` → 500 `unrecognized token`, query echoed. `q=''` → normal. | H1 confirmed: SQLite string context |
| 4 Exploitation | Column count = 3 → `sqlite_master` → `secrets` table → dump. | See [Web/08 demo](../Web/08-sql-injection.md#f-worked-demonstration-verified) (verified run) |
| 5 Verification | `FLAG{union_select_all_the_things}` matches the format, came from the `secrets` table, readable text. | — |
| 6 Documentation | Record created; lesson "error echoed full query → skip blind techniques" added to the SQLi chapter. | — |

## G. Scripts and automation: the triage pass
```bash
# Stage 1 in one go for a folder of challenge files (read-only, never executes them)
python3 SCRIPTS/ctf-toolkit/shared/file_triage.py -r chall_files/
python3 SCRIPTS/ctf-toolkit/shared/flag_search.py -r chall_files/ -p FLAG --xor
for f in chall_files/*; do python3 SCRIPTS/ctf-toolkit/shared/strings_analyzer.py "$f" --only flags,urls,crypto,fingerprints; done
```

## H. Common mistakes and troubleshooting
- **Tool roulette:** running every tool on every file. It produces noise and false leads. Every command should test a hypothesis.
- **Not reading the description:** the title is the most information-dense hint you get.
- **No notes:** you redo work, and teammates can't take over. The investigation table takes seconds per line.
- **Sunk cost:** staying on one dead hypothesis for an hour. Timebox at 30 minutes.
- **Unverified flags:** submitting intermediate values wastes attempts and may cost points on some platforms.

## I. Advanced techniques
- **Pre-mortem:** before investing heavily, ask "if this hypothesis is wrong, what would I expect to see?" and check that first.
- **Diffing as a universal tool:** compare two outputs (responses, binaries, images, memory dumps) to isolate what changed.
- **Unfamiliar categories:** search the exact distinctive strings (error messages, magic bytes, function names) and look for prior writeups of *techniques*, not of the same challenge during the event.

## J. Competition quick reference

**Universal checklist**

- [ ] Description read twice, copied into the record
- [ ] Objective + flag format written down
- [ ] Artifacts triaged (`file_triage.py`, `curl -i`, `nc`)
- [ ] Category guessed with the decision tree
- [ ] 2–5 ranked hypotheses, each with confirming evidence
- [ ] Each command tied to a hypothesis; outputs saved
- [ ] 30-minute timebox respected
- [ ] Flag format-checked, decoy-checked, submitted once
- [ ] Record + index row + one lesson saved

**Decision tree: "what kind of challenge is this?"**

```text
START
├─ Given a URL / web service? ───────────────────────────────▶ WEB (Web/README.md §1)
│    └─ also a source zip? ──▶ read source first (Web/40)
├─ Given host:port (nc) + a binary? ─────────────────────────▶ PWN (checksec, find the bug, exploit remote)
├─ Given a binary / APK / .pyc / .wasm, no remote? ──────────▶ REVERSE ENGINEERING
├─ Given numbers, ciphertext, keys, an encryption script? ───▶ CRYPTOGRAPHY
├─ Given a file to inspect (image, pcap, memory, disk, doc)? ─▶ FORENSICS
│    └─ file_triage says the extension is wrong, or there's trailing/embedded data ──▶ carve/extract first
├─ Given a name, photo, username, place, "find who/where"? ──▶ OSINT
└─ None of the above / mixed ────────────────────────────────▶ MISC
     ├─ text that looks encoded ──▶ encoding_detector.py
     ├─ archive with password ──▶ zip2john/john, bkcrack (known plaintext)
     └─ still unknown ──▶ search distinctive strings; ask the team; timebox 20 min
```

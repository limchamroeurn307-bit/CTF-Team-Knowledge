# 03. AI-Assisted CTF Solving

> **Category:** Shared Fundamentals · **Audience:** whole team
> **Builds on:** the team's Drive guide *"How to Train Claude for CTF: Talking to It by Category"* (Nov 2026, @Xenon). Its per-category prompts, `/start /hint /writeup /learn` loop and `SOLUTIONS.md` pattern format are kept and extended here.
> **Related:** [01 Universal workflow](01-universal-ctf-solving-workflow.md) · [02 Team strategy](02-team-competition-strategy.md)

> ⚠️ **Rules first.** Many competitions restrict or forbid AI assistance. Check the rules and record them in the competition log. When AI is banned, don't use it, including for "just decoding".

## A. Principles
1. **AI is an analyst, not an oracle.** It proposes hypotheses, explains code, and writes scripts. **You** run things and verify results.
2. **Never trust an AI-produced flag.** A flag is real only if it came out of *your* execution against the real artifact or service, and the scoreboard accepted it. Models can and do invent plausible flags and outputs.
3. **Give evidence, not vibes.** Exact command output beats "it doesn't work".
4. **Learn, don't outsource.** In practice and training, ask for hints first ([prompt 10](#10-hint-based-learning)). The team's skill is what wins when AI isn't allowed. (Our own history shows heavy AI reliance on past solves; the training plan corrects for this.)
5. **Keep knowledge in files, not chats.** Models don't remember between sessions. This repository (KNOWLEDGE + CHALLENGES + lessons) is the memory.

## B. Providing context efficiently
Start every AI session with a compact **context block** instead of pasting everything:

```text
CHALLENGE: <name> (<category>, <points>) – flag format FLAG{...}
DESCRIPTION: <verbatim, short>
ARTIFACTS: <file names + `file_triage.py` one-line summary each>
TARGET: <url or host:port pattern>
DONE SO FAR: <3–6 bullets: command → key result>
CURRENT HYPOTHESIS: <one line>
QUESTION: <exactly what you want: explain X / next test for H / fix this script>
MODE: hint-only | check-my-reasoning | full-solution
```

**Token hygiene:**
- Send **excerpts**, not whole files: the relevant function from Ghidra, 20 lines of the HTTP response, the `checksec` output, the first 64 bytes from `xxd`.
- Summarise long outputs with tools first (`strings_analyzer.py --only …`, `tshark -qz io,phs`, `file_triage.py --json`).
- **Point to the knowledge base** rather than re-explaining techniques: "Use the method in KNOWLEDGE/Web/27-jwt-vulnerabilities.md section E." With file-reading agents (e.g. Claude Code in the repo), the model can read the chapter itself.
- **Don't re-send writeups or large files every turn.** Keep a running `notes.md` and send its latest summary.

## C. Sharing code and artifacts safely
- Never paste **real credentials, personal data, private keys or competition-restricted files** into third-party AI services unless the rules allow it.
- Replace hostnames and IPs of non-public infrastructure with placeholders.
- Large binaries: share decompiled excerpts and metadata (hashes, sections, imports), not the file.
- Run AI-suggested commands **only** inside your VM and only against authorised targets; read every command before running it (look for `rm`, `curl | sh`, network targets you didn't intend).

## D. Validating AI output
| AI gives you… | Validate by… |
|---|---|
| A command | Read it; know what each flag does; run in the VM; compare output with what the AI predicted |
| A script | Run it on a **known-answer** input first (e.g. the lab, or a value you computed by hand) |
| An explanation of assembly/code | Check one concrete case in the debugger or with a print statement |
| A claimed vulnerability | Find the confirming evidence yourself (the "B. Recognise" test in the chapter) |
| **A flag** | **Never accept it.** Re-derive it by running the solve yourself. If the model "found" a flag without executing anything, it's invented |

**Hallucination red flags:** precise outputs for commands it couldn't have run; flag strings appearing in its explanation before you ran anything; library functions or tool flags that don't exist (check `--help`); a confident CVE number (verify it in the NVD).

## E. Workflow with an AI agent in your terminal (Claude Code style)
Adapted from the team's Drive guide:
1. `cd ~/ctf/<category>/` (or this repo's challenge folder), then start the agent there, so category notes (`CLAUDE.md`) load automatically.
2. Paste the context block (B) with **MODE**.
3. Try the next step yourself before asking. Use "hint" when stuck for about 20 minutes.
4. Correct the agent with the **reason**: "That's not the vuln, because the input is escaped. Look at the cookie instead."
5. After the solve: generate a writeup **without the flag**, then save 1–3 reusable lessons into the relevant KNOWLEDGE chapter (not just a private notes file), and record the challenge in `CHALLENGES/`.
6. Every ~10 challenges, prune lessons that are too specific or duplicated.

**Reconciling the two folder systems:** the Drive guide's `~/ctf/<category>/notes.md + writeups.md + SOLUTIONS.md` is a fine *local scratch* layout. The **canonical** home is this repository: `CHALLENGES/<year>/<event>/<category>/<slug>/` for case studies and `KNOWLEDGE/<Category>/` for reusable lessons. The `SOLUTIONS.md` entry format (Signals / Fastest path / Alternatives / Solver / Speed) is kept as [`KNOWLEDGE/SOLUTIONS.md`](../SOLUTIONS.md).

## F. Reusable prompts
Copy, fill the `<…>`, and send after the context block. Each prompt says what the AI must *not* do.

### 1. Reverse engineering analysis
```text
Here is the decompiled function that processes input (from Ghidra), plus the strings that reference it.
<paste function + relevant strings>
1) Rename variables to meaningful names and describe the algorithm step by step.
2) State what input would pass the check, as a constraint system if needed.
3) Suggest whether static inversion, z3, or dynamic tracing is the fastest route, and why.
Do not guess the flag. If you are unsure about an instruction's semantics, say so.
```
### 2. Forensics investigation
```text
Artifact: <name>, file_triage says: <one-line summary>. Checks done: <list with results>.
List the next 5 checks for this file type, ordered by likelihood × speed, with the exact command
and what output would confirm each. Don't run anything; don't assume hidden data exists.
```
### 3. Cryptography analysis
```text
Given parameters/ciphertext: <values or file excerpt>. Encryption script: <code>.
Identify which mathematical condition (if any) makes this breakable (e.g. small e, shared prime,
nonce reuse, weak PRNG). For the attack you propose, list the conditions that must hold and
how to check each one numerically before running the attack. Provide a Python/Sage script that first
CHECKS the conditions, then attacks.
```
### 4. PWN debugging
```text
checksec: <output>. Vulnerability: <your understanding>. Exploit: <script>.
GDB at crash: <registers, backtrace, x/20gx $rsp>.
Explain what the registers and stack show went wrong (offset? alignment? bad libc address? newline?).
Propose ONE change at a time and what I should see in GDB if it's correct.
```
### 5. Web exploitation
```text
Request/response pairs (trimmed):
<raw request 1> / <response 1 status, key headers, 10 lines body>
<raw request 2> / ...
Which vulnerability classes are consistent with these differences, and which are ruled out?
Give me the single most informative next request and what each possible response would mean.
```
### 6. OSINT investigation
```text
Starting clues: <list>. Verified facts so far (with sources): <list>.
Propose search strategies and exact queries (search operators, sites, tools) to find <goal>.
For each candidate result, list how I should verify it with a second independent source.
Do not suggest accessing private accounts or non-public data.
```
### 7. Unknown challenge identification
```text
Description: <verbatim>. Artifacts: <triage summaries>. Distinctive strings: <list>.
Rank the 3 most likely challenge types and, for each, the cheapest test that would confirm or refute it.
```
### 8. Script generation
```text
Write a Python 3 script that <task>. Requirements: argparse CLI, clear errors, no network access
except to <target>, prints progress, and a --selftest option that checks it against this known-answer
example: input <x> → expected <y>. Explain any non-obvious line.
```
### 9. Writeup creation
```text
Turn these notes into a challenge record using TEMPLATES/challenge_record_template.md.
Keep FACT / HYP / RESULT tags. Include failed approaches. Replace the flag with "accepted by scoreboard".
Add 1–3 reusable lessons, each pointing to the KNOWLEDGE chapter it belongs in.
<notes>
```
### 10. Hint-based learning
```text
I'm practising. Do NOT give me the solution or the flag.
Give me the smallest hint that moves me forward, phrased as a question.
If I'm on a wrong path, tell me which assumption to re-check, without saying what's right.
My current reasoning: <…>
```

## G. Building a searchable, modular knowledge base for AI use
- **One file per technique** (this repo's `KNOWLEDGE/<Category>/NN-*.md`): an agent can load just the relevant chapter.
- **Consistent sections (A–J):** "give me section J of 27-jwt" is a cheap, precise request.
- **`KNOWLEDGE/INDEX.md`** (generated) and `CHALLENGES/CHALLENGE_INDEX.md` are the entry points to give an agent first.
- **`KNOWLEDGE/SOLUTIONS.md`**: pattern library keyed by *signals*, so an agent can match a new challenge to a known fastest path.
- **Verified demos** ([LAB/web-lab](../../LAB/web-lab/)) give the AI known-good reference code to adapt instead of inventing.

## H–J. Quick reference
| | |
|---|---|
| **Before using AI** | rules allow it? context block ready? mode chosen? |
| **Send** | excerpts + exact outputs + one clear question |
| **Never** | trust a flag you didn't produce · paste secrets/restricted files · run unread commands |
| **Validate** | known-answer test for scripts · debugger check for explanations · `--help` for flags |
| **After** | writeup without flag → lessons into KNOWLEDGE → record in CHALLENGES |

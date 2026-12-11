# 02. Team Competition Strategy (Four Players)

> **Category:** Shared Fundamentals · **Audience:** whole team · **Related:** [01 Universal workflow](01-universal-ctf-solving-workflow.md) · [03 AI-assisted solving](03-ai-assisted-ctf-solving.md) · [competition log template](../../TEMPLATES/competition_log_template.md)

**Roles:** P1 Reverse Engineering + Forensics · P2 Cryptography · P3 PWN · P4 Web · **everyone** OSINT and Misc triage.
Specialise, but never become a single point of failure: every player should be able to run the first 15 minutes of any category with the [universal workflow](01-universal-ctf-solving-workflow.md).

```text
           ┌──────────── challenge board released ────────────┐
           ▼                                                   │
   ROUND 0 (10 min): everyone triages, fills tracker rows      │
           ▼                                                   │
   ASSIGN by specialty + quick-win score ──► specialists work  │
           ▼                                                   │
   every 30 min: 2-minute stand-up (status, blockers, swaps) ──┘
           ▼
   solved ─► second person verifies & submits ─► record + index ─► next challenge
   stuck 30–45 min ─► pair for 10 min or swap ─► park with notes if still stuck
```

## A. Before the competition
| Item | What "done" looks like | Owner |
|---|---|---|
| Environment | Kali/Ubuntu VM per player, snapshot taken, toolkit cloned, `pip install -r requirements.txt` OK | each player |
| Tool verification | `python3 SCRIPTS/ctf-toolkit/tests/run_tests.py` passes; category tools open (Ghidra, Burp, pwndbg, Sage/Python crypto libs, Wireshark) | each player |
| Repository sync | `git pull` on the knowledge repo; read PROJECT_STATE.md | each player |
| Communication | One chat server with channels `#general`, `#web`, `#pwn`, `#rev-forensics`, `#crypto`, `#osint-misc`, `#flags` (submission log only, no flag text if the platform allows), plus a voice channel | captain |
| Shared tracker | Copy of the competition log template (or the tracker sheet) open to all | captain |
| Rules read | AI allowed? Flag sharing? Rate limits? Automated scanners allowed? Write the answers at the top of the log | captain |
| Category revision | Each player re-reads their category's quick-reference (section J of each chapter) | each player |
| Mock run | At least one timed mock event as a team in the last two weeks ([Training guide](../../TRAINING/README.md)) | team |

## B. During the competition

### Initial distribution (first 10–15 minutes)
1. **Everyone opens the board.** Each player triages the challenges in their own category first, then unclaimed ones.
2. **Fill a tracker row per challenge:** category, points, solves-so-far (if visible), a 1-line first impression, a quick-win estimate (H/M/L).
3. **Assign:** specialists take their category. Quick wins (H) in any category go to whoever is free. Leave one player (usually whoever finishes triage first) on **misc/OSINT sweep**.

### Prioritisation formula
Work next on the challenge with the highest **points × P(solve soon) / expected time**. In practice:
- Many solves on the scoreboard + low points → quick win, take it now.
- Zero solves after 3 hours → probably hard or broken; only the specialist should touch it.
- Dynamic scoring (points drop as others solve) → speed matters more than points.

### Rules of engagement
- **Claim before you start:** set your name and `working` in the tracker. Two people on the same challenge only by agreement (pairing).
- **Write as you go:** current hypothesis + findings in the tracker row, so anyone can take over.
- **30-minute stand-ups** (2 minutes, voice): each player says *challenge / hypothesis / blocker / need help?*
- **Stuck rule:** 30–45 minutes without new evidence → ask for a 10-minute pairing. Still stuck → park it with notes and switch.
- **Share discoveries immediately** that may matter elsewhere: credentials, keys, hostnames, a reused wordlist, a decoding trick. Post in `#general`.
- **Flag verification:** the solver checks the format; a **second player** confirms and submits (avoids typos and decoys). Mark `Flag verified ✅` only after the scoreboard accepts it.
- **Don't paste flags into shared docs or commits.** Write "accepted".

### Cross-category support (who helps whom)
| Situation | Natural helper |
|---|---|
| Web challenge with a binary, or a WASM/JS blob to reverse | P1 (RE) |
| Pwn challenge where the bug is crypto-like (PRNG, custom hash) | P2 (Crypto) |
| Forensics PCAP containing an encrypted protocol | P2 |
| Web challenge needing a deserialisation gadget or native extension | P3 (PWN) |
| RE binary that's actually a web client / API | P4 (Web) |
| OSINT, misc, encodings | whoever is free |

## C. After the competition (within 48 hours)
1. **Writeups:** each solved (and seriously attempted) challenge gets a record in `CHALLENGES/<year>/<event>/<category>/<slug>/` using the template, plus a row in `CHALLENGE_INDEX.md`.
2. **Script improvements:** anything you scripted twice becomes a toolkit script (with a test).
3. **Knowledge updates:** one or two reusable lessons per challenge go into the relevant chapter (summarise and link; don't paste writeups).
4. **Retrospective (30 min):** what went well, where time was lost, which categories were weak, and what to practise.
5. **Update the tracker sheet** (skills, mock/competition performance) and the training plan.
6. **Update PROJECT_STATE.md and CHANGELOG.md**, then commit.

## D. Practical example: four players, five simultaneous challenges (fictional)
**Board at 09:00:** `login-portal` (web, 100), `crackme-ng` (rev, 200), `rsa-twins` (crypto, 200), `heap-notes` (pwn, 400), `holiday-pic` (OSINT, 100).

| Time | P1 (RE+For) | P2 (Crypto) | P3 (PWN) | P4 (Web) |
|---|---|---|---|---|
| 09:00–09:10 | triage rev + OSINT | triage crypto | triage pwn | triage web |
| 09:10 | `crackme-ng`: strings show `strcmp` → H: password check | `rsa-twins`: two moduli → H: shared prime (gcd) | `heap-notes`: glibc 2.35, UAF suspected | `login-portal`: JSON login → H: type juggling |
| 09:20 | — | gcd ≠ 1 → factors → **solved**, P4 verifies, submit ✅ | — | `{"password":null}` works → **solved**, P2 verifies ✅ |
| 09:25 | — | takes `holiday-pic` (OSINT, free player) | — | helps P3: reads the challenge's Dockerfile for the libc version |
| 09:40 | `strcmp` compares a transformed input → reverses the XOR loop → **solved** ✅ | geolocates from a shop sign; needs the street → posts it in #general | tcache poisoning plan written in the tracker | — |
| 10:00 stand-up | free → pairs with P3 on heap layout | stuck on street-level → asks P1 for EXIF/metadata check | blocker: libc leak | free → sweeps misc |
| 10:15 | finds GPS in a *thumbnail* EXIF → P2 finishes `holiday-pic` ✅ | — | leak via unsorted-bin pointer → exploit works locally, then remote ✅ (P1 verifies) | — |

Why it worked: claims prevented duplication; quick wins were done first; free players were redirected at the stand-up; every flag had a second checker.

## E. Challenge tracking template
Use [`TEMPLATES/competition_log_template.md`](../../TEMPLATES/competition_log_template.md) or the **Competition Log** tab in `CTF_Team_Progress_Tracker.xlsx`.

| Challenge | Category | Difficulty | Assigned | Status | Current hypothesis | Useful findings | Blockers | Time spent | Flag verified | Writeup |
|---|---|---|---|---|---|---|---|---|---|---|
| login-portal | Web | easy | P4 | solved | JSON null password | `null` accepted | — | 0:10 | ✅ | ✅ |
| heap-notes | PWN | hard | P3 (+P1) | working | tcache poison via UAF | glibc 2.35 from Dockerfile | libc leak | 1:05 | ☐ | ☐ |

**Status values:** `new → triage → working → blocked → solved | parked | abandoned`

## F–J. Quick reference
| | |
|---|---|
| **Before** | VMs + snapshot, toolkit tests pass, repo pulled, rules read, channels and tracker ready |
| **First 15 min** | everyone triages → tracker rows → assign by specialty + quick wins |
| **Every 30 min** | 2-minute stand-up: challenge / hypothesis / blocker / help? |
| **Stuck** | 30–45 min → pair 10 min → park with notes |
| **Flags** | solver checks format → second player verifies + submits → "accepted" (no flag text in shared files) |
| **After** | records + index + lessons + toolkit updates + retro within 48 h |

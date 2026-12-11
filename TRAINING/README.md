# Team Training and Progress Guide

**Goal:** four specialists who can each also run the first 15 minutes of any category, solve without AI when the rules require it, and document everything they learn.

Progress is tracked in **`CTF_Team_Progress_Tracker.xlsx`** (skills matrix, practice log, mock results, weak areas). Exercises: [web-exercises.md](web-exercises.md) (answer key: [answer-key/web-answer-key.md](answer-key/web-answer-key.md)). Other categories' exercise sets are **planned** (see PROJECT_STATE.md).

## 1. Training levels

| Level | Who | Focus | Exit criteria (measurable) |
|---|---|---|---|
| **Beginner** | new to a category | Recognition + first 15 minutes; beginner chapters; guided labs | Solve ≥ 80% of the category's Beginner exercises **without AI** and within the timebox; write a record for each |
| **Intermediate** | knows the basics | Speed + breadth; intermediate chapters; scripting your own solvers | ≥ 70% of Intermediate exercises within timebox; median solve time ↓ 25% vs first attempt; 2 toolkit contributions with tests |
| **Advanced** | category lead | Specialised techniques; advanced chapters; hard external CTF challenges | ≥ 50% of Advanced exercises; ≥ 3 solves on rated external CTFs; teaches one session to the team |

## 2. Weekly rhythm (12-week cycle)

| Day | Individual (specialty) | Cross-training | Team |
|---|---|---|---|
| Mon | 1 h category chapter + exercise | — | — |
| Tue | 1 h exercises (timeboxed, no AI) | — | — |
| Wed | — | 1 h **another** category's Beginner exercise | — |
| Thu | 1 h external practice (see §4) | — | — |
| Sat | — | — | **Mock / joint session** (2–4 h, alternate weeks) |
| Sun | Write records + 1 lesson into KNOWLEDGE | — | 15-min sync: tracker review |

## 3. Twelve-week progression plan (milestones)

| Weeks | Web (P4) | Everyone else (web cross-training) | Milestone check |
|---|---|---|---|
| 1–2 | Chapters 00–08; W01–W08 | W01, W03, W06, W07 | All players: 4 beginner web exercises solved |
| 3–4 | 10–14, 18, 20, 24–26, 38–40; W10–W14, W18, W20, W24–W26, W38–W40 | W08, W11, W12 | P4: all Beginner web exercises (≥ 80% in timebox) |
| 5–6 | 09, 15–17, 19, 21–22, 27–30; matching W | W24, W26, W38 | **Mock #1** (2 h, mixed) |
| 7–8 | 34–36, 41; matching W | — | P4: ≥ 70% Intermediate |
| 9–10 | 23, 31–33, 37, 42; matching W | — | **Mock #2** (4 h, full team) |
| 11–12 | external hard web challenges; teach a session | — | P4: ≥ 50% Advanced; **Mock #3** (timed, AI-off) |

Other categories follow the same shape once their chapters and exercises exist (planned; see PROJECT_STATE.md).

## 4. External practice (free)
| Category | Resource |
|---|---|
| Web | PortSwigger Web Security Academy · OverTheWire Natas · picoCTF web · TryHackMe web rooms |
| PWN | pwn.college · ROP Emporium (start ret2win) · OverTheWire Narnia/Behemoth · picoCTF binary |
| Reverse | crackmes.one (diff 1–3) · picoCTF reversing · *Reverse Engineering for Beginners* (free book) |
| Crypto | CryptoHack · Cryptopals · picoCTF crypto |
| Forensics | CyberDefenders · picoCTF forensics · Blue Team Labs Online (free tier) |
| OSINT | Sofia Santos' OSINT exercises · GeoGuessr-style challenges · TraceLabs CTF (lawful, missing-persons) |
| All | CTFtime.org (upcoming events + writeups after events) |

## 5. Mock competitions
| Mock | Length | Format | Rules | Scored on |
|---|---|---|---|---|
| #1 | 2 h | 8 lab/past challenges, mixed categories | AI allowed for explanations only | solves, flag verification discipline, tracker quality |
| #2 | 4 h | 12 challenges, simulated dynamic scoring | normal | solves, time-to-first-blood, hand-overs |
| #3 | 4 h | 12 challenges | **AI off** | solves without AI, documentation completeness |

**Running a mock:** the captain picks challenges the solver hasn't seen (lab exercises from other players' categories, retired CTF challenges from archives), runs the clock, and enforces the [team strategy](../KNOWLEDGE/Shared-Fundamentals/02-team-competition-strategy.md) rules. Afterwards, hold a 30-minute retro and record results in the tracker's "Mock Competitions" sheet.

## 6. Hint discipline (anti-AI-dependency)
1. Timebox → hint 1 → timebox → hint 2 → only then the chapter's demo or answer key.
2. When using AI in training, use [prompt 10 (hint-based learning)](../KNOWLEDGE/Shared-Fundamentals/03-ai-assisted-ctf-solving.md#10-hint-based-learning).
3. Log "AI used? yes/no" for every practice attempt in the tracker. The goal is a falling AI-assisted percentage over the 12 weeks.

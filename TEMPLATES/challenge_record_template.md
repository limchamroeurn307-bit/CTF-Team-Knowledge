---
# Copy this file to CHALLENGES/<year>/<Competition>/<Category>/<challenge-slug>/writeup.md
# Fill in every field you can. Leave unknown fields as "unknown". Never invent a value.
name: "<challenge name exactly as shown on the scoreboard>"
slug: "<lowercase-with-dashes>"
competition: "<competition or practice source, e.g. CNCC-2026, picoCTF practice>"
year: 2026
category: "<Web | PWN | Reverse-Engineering | Digital-Forensics | Cryptography | OSINT | Misc>"
subtype: "<challenge type, matching a title in KNOWLEDGE/INDEX.md>"
points: unknown
difficulty: unknown          # beginner | intermediate | advanced | unknown
status: unsolved             # solved | partial | unsolved | unverified
flag_verified: false         # true ONLY if the scoreboard accepted it
authors: ["<who worked on it>"]
record_created: YYYY-MM-DD
record_updated: YYYY-MM-DD
related_knowledge:
  - "KNOWLEDGE/<Category>/<NN-type>.md"
related_challenges: []
tags: []
---

# <Challenge name>

## 1. Challenge as given
> Paste the original description here (quote block). Include hints, attached file names and the connection info **pattern** (e.g. `nc <host> <port>`). Do not paste credentials or tokens.

- Points / difficulty:
- Flag format:
- Provided files (original names):

| File | Size | SHA-256 | Stored here? |
|---|---|---|---|
| `example.bin` | 14 KB | `sha256sum example.bin` output | no: competition material, metadata only |

## 2. Identification
- Subtype chosen: <type>
- **Clues that pointed there** (observed facts):
  - e.g. `file` output: `ELF 64-bit LSB pie executable`
- Similar types ruled out and why:

## 3. Investigation log
Keep this chronological. Tag every line: **[FACT]** (observed output), **[HYP]** (hypothesis), **[RESULT]** (what testing the hypothesis showed).

| Time | Action / command | Output (trimmed) | Tag | Interpretation |
|---|---|---|---|---|
| 00:05 | `file chall` | `ELF 64-bit ...` | FACT | Linux binary, not stripped |

## 4. Solution
Only the steps that worked, in order, each with the exact command or code and why it works.

1. ...

Solver: `scripts/solve.py` (in this folder)

## 5. Dead ends and mistakes
| Approach | Why it seemed right | Why it failed | Time lost |
|---|---|---|---|

## 6. Result
- Status: solved / partial / unsolved / unverified
- Flag: write `accepted by scoreboard, stored in team password manager` or `not obtained`. **Do not commit the flag string.**
- If unsolved: the current blocker and the next step to try.

## 7. Reusable lessons
- Lesson → which KNOWLEDGE file was updated (or "new note proposed").

## 8. Links
- General chapter(s):
- Similar archived challenges:
- External writeups read after the event:

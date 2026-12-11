# Phase 1 Gap Analysis: CTF Team Knowledge Base

Date: 2026-12-11
Phase: 1 (inspect existing materials)
Status: draft. Two inputs named in the spec are still missing; see section 1.

---

## 1. Materials the spec says exist: inspection result

| Item | Expected | Found | Notes |
|---|---|---|---|
| CTF Team Playbook (DOCX) | Existing playbook to expand | **Not found** | Not attached to the chat; no Drive file with "Playbook" in its title. |
| Toolkit Starter Pack (ZIP) | Existing scripts to reuse | **Not found** | Not attached; no Drive file with "Toolkit" in its title. |
| GitHub repo (CTF-Team-Knowledge or similar) | Reuse if present | **Could not check** | No GitHub account is linked to this session, so private repos are unreadable and nothing can be pushed. |
| Drive folder "CTF Team Preparation" | Reuse if present | **Not found** | No folder with "CTF" in its name exists in Drive. |
| Local project folders | Reuse if present | None | Workspace was empty apart from the spec. |

Until the Playbook and Toolkit turn up, this project starts from a clean base. Any content they hold still needs to be merged in later, with no duplicated sections.

## 2. Related Google Drive documents found (read-only to this connector)

| Document | Owner | What it contains | Value for this project |
|---|---|---|---|
| How to Train Claude for CTF: Talking to It by Category (Nov 2026) | ruckhasournara@ | AI-assisted workflow: per-category prompts (web, forensics, pwn, reverse), /start /hint /writeup /learn commands, a `~/ctf/` folder system with category CLAUDE.md files, a SOLUTIONS.md pattern library (Signals / Fastest path / Alternatives / Solver / Speed), and safety rules (no flags or secrets in files, Kali VM snapshots). | **High.** Becomes the base of the AI-Assisted CTF chapter (section 15). The SOLUTIONS.md entry format is good and should be kept. Gaps: it has no crypto or OSINT prompts; it has a 5-category model with no OSINT or misc; and it uses one rolling file per category, which conflicts with the spec's one-folder-per-challenge archive. A reconciliation is proposed in section 5. |
| CTF Club training (Jun–Sep 2026) | seavchheangtry@ | DevOps and infrastructure: NGINX/HTTPS, Docker, CTFd + Whale dynamic challenges, frp tunnelling, VirtualBox networking, 12-error debug journal, certification roadmap. | **Medium, different scope.** It is about *hosting* CTFs, not solving them. Worth linking from REFERENCES/ and the Docker/container misc chapter; not merged into the handbook. |
| Main - AUPP CTF Comp 2026 Plan | gamer4evermeas@ | AUCC event planning: proposal, sponsors, agenda (AUCC27 on 21 Feb 2027, 4-person teams). | **Low for content.** Gives useful context: 4-person teams and a fixed date that a training timeline could aim at. |
| CTF tools (Mar 2026) | you | Three crypto links: CryptoHack, dCode, factordb. | **Low.** These go into REFERENCES/ and the crypto chapter. |
| CTF Competition Teams - Spring 2026 (sheet) | gamer4evermeas@ | Team roster (not opened). | Possible input for the progress tracker's member names. |

All five files are owned by others or report `canEdit: false` for this connector, so none of them will be edited. New central Google Docs need to be created in a new folder.

## 3. Team experience already on record (seed for the challenge archive)

These are known past attempts that can become the first archive records **once the team supplies notes and artifacts**. No flags or outcomes will be invented.

| Year | Event | Category | Challenge | Known status |
|---|---|---|---|---|
| 2026 | auppCTF (May) | Reverse | angrybird (100 transform functions) | Solved, per team report |
| 2026 | auppCTF (May) | Forensics | PCAP with HTTP file reconstruction + stego PNG | Worked, per team report |
| 2026 | CNCC-2026 | Web | IndigoNotes (SvelteKit/MongoDB, NoSQLi + mass assignment) | Solved, per team report |
| 2026 | CNCC-2026 | OSINT | Cambodian cyclist | Partial |
| 2026 | (unknown) | Web | pip-package code execution | Unknown |
| 2026 | (unknown) | Crypto | Hash / impostor puzzle | Unresolved |

## 4. Gaps against the spec

**Content gaps (everything in spec sections 5–11 is missing).** The spec lists about **235 challenge types** that each need the 10-part A–J structure:

| Category | Types in spec | Existing coverage |
|---|---|---|
| Reverse Engineering | 28 (+7 language sub-types) | Prompts only (Claude guide) |
| Digital Forensics | 28 | Prompts only |
| Cryptography | 44 | 3 links |
| PWN | 42 | Prompts only |
| Web | 42 | Prompts only |
| OSINT | 23 | None |
| Misc | 22 | None |
| Universal workflow, team strategy, AI chapter, exercises | 4 chapters | AI chapter partially covered |

**Toolkit gaps.** No scripts exist. The spec asks for about 40 scripts across 8 folders.

**Storage gaps.**
- GitHub: not connected. The repo is being built locally under `CTF-Team-Knowledge/`; pushing it is blocked until GitHub is linked.
- Google Drive: no folder and none of the 4 central Docs exist. The Drive connector can create files in your Drive.

**Environment gaps (affect what can be marked "tested").** This workspace already has python3, gcc, gdb, objdump, readelf, git, pandoc and libreoffice. Missing: pwntools, pycryptodome, z3, sympy, gmpy2, scapy (installable with pip), and binwalk, exiftool, tshark, radare2, checksec, ROPgadget and SageMath (system packages; availability unknown). Anything that relies on a missing tool will be marked **untested** rather than verified.

## 5. Decisions proposed

1. **Repo structure:** follow spec section 20 (KNOWLEDGE/ vs CHALLENGES/ kept separate), one Markdown file per challenge type, so chapters stay modular for AI loading.
2. **Reconcile with the Claude-training guide:** keep its SOLUTIONS.md pattern format as `KNOWLEDGE/SOLUTIONS.md`. Map its rolling `notes.md`/`writeups.md` onto per-challenge folders under `CHALLENGES/`. Add crypto, OSINT and misc to its category routing.
3. **Build order:** Markdown sources are canonical; DOCX/PDF/XLSX are generated from them with pandoc and Python, so the documents can be regenerated whenever the knowledge base grows.
4. **Scale:** 235 types at full A–J depth with tested demos is a multi-session job. Each session ends with PROJECT_STATE.md showing exactly which types are complete, drafted, or not started.

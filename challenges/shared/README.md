# Shared fundamentals: Workflow, Team Play, Tools, Training

Shared by all four players: the universal workflow, competition and training routine, AI rules and core tools. Category material lives in `challenges/<category>/` (type guides in `challenge-types/`, tool notes in `tools/`, scripts in `scripts/`); see [KNOWLEDGE_INDEX](../../KNOWLEDGE_INDEX.md) for what exists.

---

## 1. Universal solving workflow
Use it on every challenge. It prevents the three big time-wasters: running random tools, forgetting what you tried, and submitting unverified flags.

1. **Triage (≈5 min).** Read the description twice and copy it into the record. Write the objective in one line and the flag format. Inventory artifacts without executing them: `python3 challenges/shared/scripts/file_triage.py *` for files, `curl -i URL` or `nc host port` for services.
2. **Hypotheses (≈5 min).** List 2–5 specific, testable explanations and rank them by *likelihood × cheapness to test*. For each, write the evidence that would confirm it (e.g. "SQLi: `'` → error **and** `''` → normal").
3. **Investigate.** Test the top hypothesis with the smallest experiment, changing one variable at a time. Save outputs in the challenge folder. Log each action as **FACT** (observed), **HYP** (guess) or **RESULT** (test outcome).
4. **Solve.** Follow the best-supported hypothesis. Verify each assumption before building on it. If evidence contradicts you, go back to step 2. **Timebox: 30 minutes without new evidence → ask a teammate or switch.**
5. **Verify the flag.** Exact format? Readable? Not a decoy (`FLAG{not_this_one}`)? Submit once and record accepted/rejected. Never write the flag text into shared files.
6. **Document.** Create the record from [CHALLENGE_TEMPLATE.md](../../CHALLENGE_TEMPLATE.md) under `challenges/<category>/challenge-types/<type>/<name-event-year>/writeup.md`, add it to [KNOWLEDGE_INDEX](../../KNOWLEDGE_INDEX.md), and put one reusable lesson into that type's `README.md`.

**Decision tree: which category?**
```text
URL / web service ─────────────────────────────▶ WEB   (source zip given? read it first)
host:port + binary ────────────────────────────▶ PWN
binary / APK / .pyc / .wasm, no remote ────────▶ REVERSE ENGINEERING
numbers, ciphertext, keys, encryption script ──▶ CRYPTO
file to inspect (image, pcap, memory, disk) ───▶ FORENSICS  (wrong extension / trailing data? carve first)
name, photo, username, place, "find who/where" ▶ OSINT
anything else ─────────────────────────────────▶ MISC (encoded text → encoding_detector.py; locked zip → zip2john/bkcrack)
```

## 2. Linux, Python and HTTP essentials
| Need | Command |
|---|---|
| What is this file? | `file x` · `xxd x \| head` · `python3 challenges/shared/scripts/file_triage.py x` |
| Strings, grouped | `strings -a -n 4 x` · `python3 challenges/shared/scripts/strings_analyzer.py x` |
| Find a flag anywhere (also base64/hex/XOR/ROT) | `python3 challenges/shared/scripts/flag_search.py -r dir/ --xor` |
| Decode nested encodings | `python3 challenges/shared/scripts/encoding_detector.py '<blob>'` |
| Identify / crack a hash | `python3 challenges/shared/scripts/hash_identifier.py <hash> -w words.txt` |
| Raw HTTP | `curl -i -X METHOD -H 'Name: v' -b 'c=v' -d 'a=1' URL` · `--path-as-is` keeps `../` |
| Talk to a TCP challenge | `nc host port` · in Python: `socket.create_connection((host, port))` or pwntools `remote()` |
| Python one-liners | `python3 -c "import base64;print(base64.b64decode('...'))"` |

**Python habits:** use `requests.Session()` (keeps cookies), `bytes.fromhex` / `.hex()`, `int.from_bytes(b, 'big')`, `pow(a, -1, m)` (modular inverse), `json=` for JSON bodies, and `allow_redirects=False` to see redirects. Script anything you do more than twice.

**Networking basics:** a site is identified by host + port + scheme. `127.0.0.1` is loopback. `10/8`, `172.16/12` and `192.168/16` are private ranges. DNS maps names to IPs (`dig`, `nslookup`). HTTP is text over TCP (`Host`, `Cookie`, `Content-Type`, `Content-Length` matter most).

**Git:** `git log -p`, `git show <sha>:path`, `git log --all`, `git stash list` and `git fsck --lost-found` recover "deleted" secrets.

## 3. Team play (four players)
| Phase | What to do |
|---|---|
| **Before** | VM with snapshot; `git pull` this repo; `pip install -r challenges/web/scripts/requirements.txt`; `python3 challenges/shared/scripts/tests/run_tests.py` passes; category tools open (Ghidra, Burp, pwndbg, Python crypto libs, Wireshark); read the rules (AI allowed? scanners allowed? writeups allowed?); one chat with channels per category plus `#flags`. |
| **First 15 min** | Everyone triages their own category first, then unclaimed challenges. Write one tracker row per challenge (category, points, first impression, quick-win H/M/L). Specialists take their category; quick wins go to whoever is free. |
| **During** | Claim a challenge before starting. Keep "current hypothesis / findings / blocker" up to date in the tracker so anyone can take over. Stand-up every 30 min (2 min: challenge, hypothesis, blocker, help?). Stuck 30–45 min → 10-min pairing → park it with notes. Share credentials, keys and tricks immediately. Prioritise by points × P(solve soon) / time. Many solves on the board + low points means a quick win. |
| **Flags** | Solver checks the format → **a second player verifies and submits** → mark "accepted" (no flag text in shared files). |
| **After (≤48 h)** | Record every serious attempt in `challenges/`, add lessons to the type guides, turn repeated work into tested scripts, hold a 30-min retro, update PROJECT_STATE. |

**Cross-help:** web challenge with a binary or WASM → P1 · pwn bug that is crypto-like (PRNG, custom hash) → P2 · encrypted protocol in a PCAP → P2 · deserialisation gadgets → P3 · RE binary that is really an API client → P4.

**Live tracker** (copy into the team chat or a sheet during events):

| Challenge | Category | Difficulty | Assigned | Status | Current hypothesis | Findings | Blockers | Time | Flag verified | Writeup |
|---|---|---|---|---|---|---|---|---|---|---|

Status values: `new → triage → working → blocked → solved / parked / abandoned`.

## 4. Using AI assistants
1. **Check the rules first.** Many events restrict AI.
2. **Never trust an AI-produced flag.** A flag is real only when it came out of *your* execution against the real artifact and the scoreboard accepted it.
3. **Send evidence, not vibes:** exact commands and trimmed outputs, plus one clear question and a mode (`hint-only` / `check-my-reasoning` / `full-solution`).
4. **Share safely:** no credentials, personal data or restricted competition files. Send excerpts (a function, 20 response lines), not whole binaries.
5. **Validate everything:** read every command before running it (in the VM, against authorised targets only). Test generated scripts on a known-answer input. Check tool flags with `--help` and CVE numbers in NVD.
6. **Learn, don't outsource:** in practice, ask for the smallest hint, phrased as a question.

Context block to start an AI session:
```text
CHALLENGE: <name> (<category>, <points>), flag format FLAG{...}
DESCRIPTION: <verbatim>
ARTIFACTS: <file names + one-line triage each>
DONE SO FAR: <command → key result, 3-6 bullets>
HYPOTHESIS: <one line>
QUESTION: <exactly what you want>    MODE: hint-only | check-my-reasoning | full-solution
```

## 5. Training
- **Weekly rhythm:** 2 h in your specialty, 1 h cross-training in another category, a team session or mock every other weekend, records written the same week.
- **Levels and exit criteria:**
  - Beginner: ≥ 80% of a category's beginner exercises, without AI, within the timebox (20 min).
  - Intermediate: ≥ 70% of intermediate exercises within 40 min, plus 2 tested script contributions.
  - Advanced: ≥ 50% of advanced exercises within 60 min, plus solves in rated external CTFs, and teaches one session.
- **Mock competitions:** #1 2 h mixed (AI for explanations only) · #2 4 h, full team · #3 4 h, AI off. Hold a retro after each.
- **Exercises:** each category lab has a learner-facing `EXERCISES.md` (objective, target, tools, hints, how to verify), e.g. [web](../web/scripts/lab/EXERCISES.md). Solutions are kept separately: the type guide's *Worked example* and `solves/sNN_*.py`. Don't open them before attempting.
- **External practice (free):** PortSwigger Web Security Academy, picoCTF, OverTheWire, pwn.college, ROP Emporium, CryptoHack, Cryptopals, crackmes.one, CyberDefenders, CTFtime (writeups after events).

## 6. Core tools (install once)
| Tool | Category | Install | Key usage |
|---|---|---|---|
| Burp Suite Community | web | Kali: `burpsuite` | Proxy → Repeater (Ctrl+R); turn Intercept off when not editing |
| ffuf | web | `apt install ffuf` | `ffuf -u http://t/FUZZ -w common.txt -e .bak,.zip -fc 404 -fs <soft404>` |
| sqlmap | web | `apt install sqlmap` | only after understanding the bug: `sqlmap -u URL -p q --batch` |
| SecLists | all | `apt install seclists` | `/usr/share/seclists/Discovery/Web-Content/common.txt` |
| CyberChef | all | gchq.github.io/CyberChef (works offline) | quick encode/decode chains |
| hashcat / john | crypto, all | `apt install hashcat john` | `hashcat -m 16500 jwt.txt rockyou.txt` (JWT) |
| pycryptodome, sympy, gmpy2 | crypto | `pip install pycryptodome sympy gmpy2` | AES/RSA helpers, factoring, integer roots |
| pwntools, gdb + pwndbg | pwn | `pip install pwntools` | `remote()`, `cyclic()`, `ELF()` |
| Ghidra | reverse | ghidra-sre.org | decompile, rename variables, follow cross-references |
| Wireshark / tshark | forensics | `apt install wireshark tshark` | `tshark -r x.pcap -qz io,phs` |

Team scripts: [shared](scripts/README.md) · [web](../web/scripts/README.md). All tested; see [TEST_RESULTS.md](scripts/tests/TEST_RESULTS.md).

## 7. Glossary (short)
**Oracle:** any behaviour that answers yes/no for the attacker. **Sink/source:** where attacker data enters (source) and the dangerous operation it reaches (sink). **Origin vs site:** origin = scheme + host + port; site = scheme + registrable domain (ports and subdomains ignored). **HttpOnly / SameSite:** cookie flags that block JS access / limit cross-site sending. **Soft-404:** a server returns 200 for missing paths. **AEAD:** encryption with built-in integrity (AES-GCM, ChaCha20-Poly1305). **Gadget:** an existing code fragment chained into an exploit. **IDOR/BOLA:** object accessed by ID without an ownership check.

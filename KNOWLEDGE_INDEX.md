# Knowledge Index

## Category guides
| Guide | Owner | Status | Verified examples |
|---|---|---|---|
| [fundamentals.md](knowledge/fundamentals.md): workflow, team play, AI use, training, core tools | all | ✅ written | n/a |
| [web.md](knowledge/web.md): 42 types + 42 exercises | P4 | ✅ complete | 42/42 run in `scripts/labs/web-lab` |
| crypto.md: 44 types | P2 | 🔄 in progress (lab: 15/44 examples written) | `scripts/labs/crypto-lab` |
| pwn.md | P3 | ⏳ planned | — |
| reverse-engineering.md | P1 | ⏳ planned | — |
| forensics.md | P1 | ⏳ planned | — |
| osint.md | all | ⏳ planned | — |
| misc.md | all | ⏳ planned | — |

Guides are created only when they're written (no empty files). Planned types, so nothing is forgotten:
- **crypto:** Caesar, Vigenère, affine, substitution, transposition, frequency analysis, known plaintext · base64, hex, binary, ASCII/Unicode, custom encodings, XOR, repeating-key XOR, bitwise transforms · AES, ECB/CBC/CTR/GCM, DES/3DES, ChaCha20, RSA, Diffie-Hellman, ECC, hashes, HMAC, signatures, password hashing, padding · weak RSA parameters, shared primes, small exponent, common modulus, Wiener, Håstad broadcast, factoring, discrete logs, weak RNG, PRNG prediction, LFSR, timing/side channels, nonce reuse, padding oracle, length extension, collisions, chosen plaintext/ciphertext.
- **pwn:** ELF/registers/calling conventions/stack & heap/memory layout · stack overflow, ret2win, ret2libc, ROP, format strings, integer/signedness, OOB read/write, UAF, double free, heap overflow, arbitrary read/write, races/TOCTOU, stack pivot, off-by-one, canary leaks, partial overwrites, seccomp, shellcode · NX, PIE, RELRO, canaries, ASLR, ret2csu, SROP, ORW, heap techniques, glibc specifics, GOT/PLT, kernel basics.
- **reverse-engineering:** password/key checks, custom encodings, XOR, algorithm reversing, control flow, obfuscation, packing, anti-debugging, static vs dynamic, crypto reversing, malware, Android, firmware · C/C++, Rust, Go, Java, .NET, Python, JavaScript · symbolic execution, Z3, VM obfuscation, bytecode, anti-VM, self-modifying code, protocols, licence checks, game/save files, multi-stage, unpacking, hardware, WASM.
- **forensics:** file signatures, metadata/EXIF, steganography, image/audio/video, documents, archives, carving, deleted files, disk images, memory, PCAP, DNS, HTTP(S), browser artifacts, Windows/Linux/auth logs, timelines, email, registry, malware traces, SQLite, cloud/app logs, Git history, unusual formats.
- **osint:** usernames, emails, domains, DNS, IPs, reverse image search, geolocation, landmarks, maps/satellite, social media, archives, WHOIS, certificate transparency, search operators, public documents, metadata, GitHub/code, lawful breach-data puzzles, organisations, timelines, identity correlation, source verification.
- **misc:** programming, algorithms, maths/number theory/combinatorics/probability, QR/barcodes, Unicode tricks, esoteric languages, image/audio/video puzzles, file-format puzzles, blockchain, Docker, Git history, network configuration, data transformation, multi-stage puzzles, locked archives, hidden text, stego puzzles, unfamiliar challenges.

## Challenge archive
Records live at `challenges/<category>/<challenge-type>/<challenge-name-competition-year>/writeup.md` (template: [CHALLENGE_TEMPLATE.md](CHALLENGE_TEMPLATE.md)). Before adding one, search this table and the folder, and update an existing record instead of duplicating it.

| Competition | Year | Challenge | Category | Type | Status | Record |
|---|---|---|---|---|---|---|
| _no records yet_ | | | | | | |

### Reported but not yet recorded (no notes or files in the repo yet)
Create these records when someone provides the notes or authorised files. Don't reconstruct details from memory.

| Competition | Year | Challenge | Category | Likely type | Reported status |
|---|---|---|---|---|---|
| CNCC-2026 | 2026 | IndigoNotes (SvelteKit + MongoDB) | web | nosql-injection + mass-assignment | solved |
| CNCC-2026 | 2026 | Cambodian cyclist | osint | image-geolocation | partial |
| auppCTF | 2026 | angrybird (100 transform functions) | reverse-engineering | algorithm-reversing | solved |
| auppCTF | 2026 | PCAP with HTTP file + stego PNG | digital-forensics | pcap-analysis | attempted |
| unknown | 2026 | pip-package code execution | web | code-execution / supply-chain | unknown |
| unknown | 2026 | hash / impostor puzzle | cryptography | hash-functions | unsolved |

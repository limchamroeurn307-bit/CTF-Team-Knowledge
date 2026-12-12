# Game and save-file reversing

> **Category:** Reverse Engineering · File formats · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s20_game_save.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Algorithm reversing (invertible transforms)](../algorithm-reversing/README.md) · [Firmware analysis](../firmware-analysis/README.md)
> **Practice first:** exercise R20 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Games store state in save files with a custom layout and an integrity check. Reversing the loader gives you the layout and the checksum, so you can edit values and re-sign the file.
- **Objective:** Change a value (gold, level, unlocked flag) and fix the checksum.
- **Concepts:** Struct layouts, little-endian integers, CRC32/hash checks, hex editing.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- A save file plus a binary that reads it; 'checksum mismatch'/'corrupted' messages.
- Constants like `0xEDB88320` (CRC32), `0x811C9DC5` (FNV), MD5/SHA init values.

## Prerequisites

- `struct.pack('<I', …)`; offsets of packed structs.
- CRC32 is standard (zlib, `crc32` command, gzip trailer).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| xxd / hexedit / ImHex | View and edit bytes (ImHex: patterns for structs) | `xxd save.dat` |
| crc32 / python zlib | Recompute CRC32 | `crc32 body.bin` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| Cheat Engine / scanmem | Find values in a running game (memory editing) | `scanmem` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. Read the loader: struct layout and the integrity check (which bytes, which algorithm).
2. Change the value in a copy of the save.
3. Recompute the check over the same byte range and write it back in the right byte order.
4. Load the edited save.

**If that fails:**
- Keyed hash (HMAC) → find the key in the binary.
- Encrypted saves → reverse the encryption or patch the check in the game instead.

## Worked example (verified in the local lab)

`game` loads `save.dat` (magic, version, level, gold, name, CRC32) and sells the flag for 1,000,000 gold.

Challenge files (`public/20/`): `game`, `save.dat`

<!-- BEGIN demo-code s20 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s20_game_save.py`_

```python
"""20 Game save editing: the struct layout and the CRC-32 polynomial (0xEDB88320) come from the binary.
Set gold to 1,000,000 in a copy, recompute the CRC (zlib.crc32 is the same function), load it."""
import shutil
import struct
import zlib
from common import pub, sh, run, step, show, done, find_flag

g = pub("20", "game")
show("polynomial in the code", sh(f"objdump -d -M intel {g} | grep -o '0xedb88320' | head -1").strip())
show("original run", run(g, "").strip().splitlines())
save = pub("20", "save.dat").read_bytes()
magic, ver, lvl, gold = struct.unpack("<4sHHI", save[:12])
show("save fields", f"magic {magic} version {ver} level {lvl} gold {gold} name {save[12:28].rstrip(b'\\0')} crc {save[28:32].hex()}")
show("crc matches zlib.crc32", struct.unpack("<I", save[28:])[0] == zlib.crc32(save[:28]))
work = pub("20").parent / "20-edit"
shutil.rmtree(work, ignore_errors=True); work.mkdir(); shutil.copy(g, work / "game")
rec = save[:8] + struct.pack("<I", 1_000_000) + save[12:28]
(work / "save.dat").write_bytes(rec + struct.pack("<I", zlib.crc32(rec)))
step("gold = 1000000, new CRC appended")
out = run(work / "game", "")
show("edited run", out.strip().splitlines())
shutil.rmtree(work)
done(find_flag(out))
```
<!-- END demo-code s20 -->

Output of the verified run:

<!-- BEGIN demo-output s20 -->
```text
$ python3 solves/s20_game_save.py
polynomial in the code: 0xedb88320
    original run: ['Welcome back player1: level 7, 150 gold', 'Shop: the flag costs 1000000 gold.']
    save fields: magic b'SAVE' version 1 level 7 gold 150 name b'player1\x00\x00\x00\x00\x00\x00\x00\x00\x00' crc 56859402
    crc matches zlib.crc32: True
[*] gold = 1000000, new CRC appended
    edited run: ['Welcome back player1: level 7, 1000000 gold', 'Shop: you bought the flag: FLAG{fix_the_checksum_get_rich}']
[+] FLAG: FLAG{fix_the_checksum_get_rich}
```
<!-- END demo-output s20 -->

**Why it works:** the CRC covers bytes 0–27 with the standard polynomial; after setting gold, the new CRC is written little-endian at offset 28.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s20 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s20_game_save.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 20 Save editing from a Kali terminal: xxd shows the layout, printf | dd writes gold = 1000000 (0x000f4240,
# little-endian at offset 8), crc32 (or gzip's trailer) recomputes the checksum over bytes 0-27.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=20; rm -rf /tmp/g$N; cp -r ../public/$N /tmp/g$N; cd /tmp/g$N
objdump -d -M intel game | grep -o '0xedb88320' | head -1
xxd save.dat; ./game
printf '\x40\x42\x0f\x00' | dd of=save.dat bs=1 seek=8 conv=notrunc status=none
head -c 28 save.dat > body.bin; crc=$(crc32 body.bin); echo "[*] new crc32 $crc"
printf "\\x${crc:6:2}\\x${crc:4:2}\\x${crc:2:2}\\x${crc:0:2}" | xargs -0 printf '%b' | dd of=save.dat bs=1 seek=28 conv=notrunc status=none
xxd save.dat; ./game | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s20 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s20 -->
```text
$ bash solves/s20_game_save.sh
0xedb88320
00000000: 5341 5645 0100 0700 9600 0000 706c 6179  SAVE........play
00000010: 6572 3100 0000 0000 0000 0000 5685 9402  er1.........V...
Welcome back player1: level 7, 150 gold
Shop: the flag costs 1000000 gold.
[*] new crc32 f7bb1d2d
00000000: 5341 5645 0100 0700 4042 0f00 706c 6179  SAVE....@B..play
00000010: 6572 3100 0000 0000 0000 0000 2d1d bbf7  er1.........-...
Welcome back player1: level 7, 1000000 gold
Shop: you bought the flag: FLAG{fix_the_checksum_get_rich}
[+] FLAG: FLAG{fix_the_checksum_get_rich}
```
<!-- END demo-kali-output s20 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Writing the CRC big-endian.
- Checksumming the whole file including the old checksum.

### Advanced techniques and variations

- Unity/Unreal saves (serialized objects, compression).
- Online games: the server keeps the real state; save editing only affects offline values.

## Quick reference

| Clue / situation | First action |
|---|---|
| `checksum mismatch` | Find the algorithm + range, recompute |
| `0xEDB88320` in code | CRC32 |

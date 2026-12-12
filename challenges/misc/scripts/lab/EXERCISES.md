# Misc practice exercises

Learner-facing only: **no solutions here.** Exercise M*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/misc/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

Exercises M04, M06 and M12 are network services on 127.0.0.1 started by `run_all.py --serve`.

| # | Exercise | Type | Level |
|---|---|---|---|
| M01 | [One layer at a time](#m01-one-layer-at-a-time) | [Encoding chains (data transformation)](../../challenge-types/encoding-chains/README.md) | Beginner → Intermediate |
| M02 | [Invert then scan](#m02-invert-then-scan) | [QR codes and barcodes](../../challenge-types/qr-and-barcodes/README.md) | Beginner |
| M03 | [Plus, minus, brackets and dots](#m03-plus-minus-brackets-and-dots) | [Esoteric programming languages](../../challenge-types/esoteric-languages/README.md) | Beginner |
| M04 | [Faster than humans](#m04-faster-than-humans) | [Programming challenges (scripted interaction)](../../challenge-types/programming-challenges/README.md) | Beginner → Intermediate |
| M05 | [Invisible ink](#m05-invisible-ink) | [Unicode tricks and zero-width steganography](../../challenge-types/unicode-steganography/README.md) | Beginner → Intermediate |
| M06 | [Subclasses open every door](#m06-subclasses-open-every-door) | [Python jails (pyjail escapes)](../../challenge-types/python-jail/README.md) | Intermediate → Advanced |
| M07 | [Dits and dahs](#m07-dits-and-dahs) | [Morse code in audio](../../challenge-types/morse-code-audio/README.md) | Beginner |
| M08 | [Two tones per key](#m08-two-tones-per-key) | [DTMF (telephone keypad tones)](../../challenge-types/dtmf-tones/README.md) | Beginner |
| M10 | [Private is public](#m10-private-is-public) | [Blockchain: smart contract storage and bytecode](../../challenge-types/smart-contract-storage/README.md) | Beginner → Intermediate |
| M11 | [Deleted but shipped](#m11-deleted-but-shipped) | [Docker image layers](../../challenge-types/docker-image-layers/README.md) | Beginner |
| M12 | [Shortest way out](#m12-shortest-way-out) | [Algorithmic programming challenges](../../challenge-types/algorithmic-challenges/README.md) | Beginner → Intermediate |
| M13 | [Remainders](#m13-remainders) | [Maths and number theory puzzles](../../challenge-types/maths-number-theory/README.md) | Beginner → Intermediate |
| M14 | [Type 7](#m14-type-7) | [Network device configuration analysis](../../challenge-types/network-configuration/README.md) | Beginner |
| M15 | [One stage at a time](#m15-one-stage-at-a-time) | [Multi-stage puzzles](../../challenge-types/multi-stage-puzzles/README.md) | Beginner → Intermediate |

## M01. One layer at a time

- **Objective:** Recover the flag from `message.txt`.
- **Category / type:** Misc / Encoding chains (data transformation)
- **Files / target:** `public/01/`
- **Tools:** CyberChef or Python
- **Verify:** your flag matches the one `python3 run_all.py 01` prints in `results/s01.txt`.

<details><summary>Hint 1</summary>

What alphabet does the outer layer use?
</details>
<details><summary>Hint 2</summary>

If hex decodes to junk, read it the other way round.
</details>

## M02. Invert then scan

- **Objective:** Decode `badge.png`.
- **Category / type:** Misc / QR codes and barcodes
- **Files / target:** `public/02/`
- **Tools:** zbarimg or pyzbar
- **Verify:** your flag matches the one `python3 run_all.py 02` prints in `results/s02.txt`.

<details><summary>Hint 1</summary>

Scanners expect a particular colour scheme.
</details>
<details><summary>Hint 2</summary>

Change the image, not the scanner.
</details>

## M03. Plus, minus, brackets and dots

- **Objective:** Find out what `program.txt` prints.
- **Category / type:** Misc / Esoteric programming languages
- **Files / target:** `public/03/`
- **Tools:** esolang interpreter
- **Verify:** your flag matches the one `python3 run_all.py 03` prints in `results/s03.txt`.

<details><summary>Hint 1</summary>

Which characters appear in the file?
</details>
<details><summary>Hint 2</summary>

Which language uses exactly those?
</details>

## M04. Faster than humans

- **Objective:** Answer all questions of the service on 127.0.0.1:61004.
- **Category / type:** Misc / Programming challenges (scripted interaction)
- **Files / target:** `nc 127.0.0.1 61004` (started by `run_all.py --serve`)
- **Tools:** Python socket or pwntools
- **Verify:** your flag matches the one `python3 run_all.py 04` prints in `results/s04.txt`.

<details><summary>Hint 1</summary>

Look at the exact format of one question.
</details>
<details><summary>Hint 2</summary>

Read a line, compute, send, repeat.
</details>

## M05. Invisible ink

- **Objective:** Find the hidden message in `note.txt`.
- **Category / type:** Misc / Unicode tricks and zero-width steganography
- **Files / target:** `public/05/`
- **Tools:** Python unicodedata or a hex dump
- **Verify:** your flag matches the one `python3 run_all.py 05` prints in `results/s05.txt`.

<details><summary>Hint 1</summary>

Count the characters. Does it match what you see?
</details>
<details><summary>Hint 2</summary>

Two different invisible characters can mean 0 and 1.
</details>

## M06. Subclasses open every door

- **Objective:** Read flag.txt through the calculator on 127.0.0.1:61006.
- **Category / type:** Misc / Python jails (pyjail escapes)
- **Files / target:** `nc 127.0.0.1 61006` (started by `run_all.py --serve`)
- **Tools:** Python, nc
- **Verify:** your flag matches the one `python3 run_all.py 06` prints in `results/s06.txt`.

<details><summary>Hint 1</summary>

Every object knows its class, and every class knows `object`.
</details>
<details><summary>Hint 2</summary>

Which loaded class gives you access to the `os` module's functions?
</details>

## M07. Dits and dahs

- **Objective:** Decode the beacon.
- **Category / type:** Misc / Morse code in audio
- **Files / target:** `public/07/`
- **Tools:** Audacity or Python
- **Verify:** your flag matches the one `python3 run_all.py 07` prints in `results/s07.txt`.

<details><summary>Hint 1</summary>

What is the shortest tone? Use it as your unit.
</details>
<details><summary>Hint 2</summary>

How long are the silences between letters compared with inside a letter?
</details>

## M08. Two tones per key

- **Objective:** Decode the phone call.
- **Category / type:** Misc / DTMF (telephone keypad tones)
- **Files / target:** `public/08/`
- **Tools:** multimon-ng, Audacity or Python
- **Verify:** your flag matches the one `python3 run_all.py 08` prints in `results/s08.txt`.

<details><summary>Hint 1</summary>

How many frequencies does each beep contain?
</details>
<details><summary>Hint 2</summary>

The decoded keys contain `*` and `#`. What could they separate?
</details>

## M10. Private is public

- **Objective:** Read the vault password from storage.
- **Category / type:** Misc / Blockchain: smart contract storage and bytecode
- **Files / target:** `public/10/`
- **Tools:** jq, Python (keccak)
- **Verify:** your flag matches the one `python3 run_all.py 10` prints in `results/s10.txt`.

<details><summary>Hint 1</summary>

Which slot holds `password`?
</details>
<details><summary>Hint 2</summary>

What does an odd value in a string's slot tell you?
</details>

## M11. Deleted but shipped

- **Objective:** Find the password removed from the image.
- **Category / type:** Misc / Docker image layers
- **Files / target:** `public/11/`
- **Tools:** tar, jq
- **Verify:** your flag matches the one `python3 run_all.py 11` prints in `results/s11.txt`.

<details><summary>Hint 1</summary>

How many layers are there, and what does each add?
</details>
<details><summary>Hint 2</summary>

What does a `.wh.` file do?
</details>

## M12. Shortest way out

- **Objective:** Solve five mazes in time.
- **Category / type:** Misc / Algorithmic programming challenges
- **Files / target:** `nc 127.0.0.1 61012` (start with `python3 run_all.py --serve`)
- **Tools:** Python or ncat + Python
- **Verify:** your flag matches the one `python3 run_all.py 12` prints in `results/s12.txt`.

<details><summary>Hint 1</summary>

Several paths may exist. Which search guarantees the shortest one?
</details>
<details><summary>Hint 2</summary>

Read the maze until the END line before answering.
</details>

## M13. Remainders

- **Objective:** Open the vault.
- **Category / type:** Misc / Maths and number theory puzzles
- **Files / target:** `public/13/`
- **Tools:** Python + sympy
- **Verify:** your flag matches the one `python3 run_all.py 13` prints in `results/s13.txt`.

<details><summary>Hint 1</summary>

Which theorem combines remainders modulo different numbers?
</details>
<details><summary>Hint 2</summary>

The answer is a number; how do you turn a number into text?
</details>

## M14. Type 7

- **Objective:** Recover the backup user's password.
- **Category / type:** Misc / Network device configuration analysis
- **Files / target:** `public/14/`
- **Tools:** Python or bash
- **Verify:** your flag matches the one `python3 run_all.py 14` prints in `results/s14.txt`.

<details><summary>Hint 1</summary>

Is type 7 a hash or an encoding?
</details>
<details><summary>Hint 2</summary>

What do the first two digits of a type 7 string mean?
</details>

## M15. One stage at a time

- **Objective:** Get from the poster to the flag.
- **Category / type:** Misc / Multi-stage puzzles
- **Files / target:** `public/15/`
- **Tools:** file, unzip, a Morse table, base32
- **Verify:** your flag matches the one `python3 run_all.py 15` prints in `results/s15.txt`.

<details><summary>Hint 1</summary>

Is there anything after the PNG's last chunk?
</details>
<details><summary>Hint 2</summary>

Which encoding uses only capital letters, digits 2–7 and `=`?
</details>

# Misc practice exercises

Learner-facing only: **no solutions here.** Exercise M*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/misc/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

Exercises M04 and M06 are network services on 127.0.0.1 started by `run_all.py --serve`.

| # | Exercise | Type | Level |
|---|---|---|---|
| M01 | [One layer at a time](#m01-one-layer-at-a-time) | [Encoding chains (data transformation)](../../challenge-types/encoding-chains/README.md) | Beginner → Intermediate |
| M02 | [Invert then scan](#m02-invert-then-scan) | [QR codes and barcodes](../../challenge-types/qr-and-barcodes/README.md) | Beginner |
| M03 | [Plus, minus, brackets and dots](#m03-plus-minus-brackets-and-dots) | [Esoteric programming languages](../../challenge-types/esoteric-languages/README.md) | Beginner |
| M04 | [Faster than humans](#m04-faster-than-humans) | [Programming challenges (scripted interaction)](../../challenge-types/programming-challenges/README.md) | Beginner → Intermediate |
| M05 | [Invisible ink](#m05-invisible-ink) | [Unicode tricks and zero-width steganography](../../challenge-types/unicode-steganography/README.md) | Beginner → Intermediate |
| M06 | [Subclasses open every door](#m06-subclasses-open-every-door) | [Python jails (pyjail escapes)](../../challenge-types/python-jail/README.md) | Intermediate → Advanced |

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

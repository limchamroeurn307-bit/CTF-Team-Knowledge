# Cryptography practice exercises

Learner-facing only: **no solutions here.** Exercise C*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/cryptography/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

Types 16–44 (modern ciphers and attacks) are being added; their exercises will appear here when their solves pass.

| # | Exercise | Type | Level |
|---|---|---|---|
| C01 | [Rotate and read](#c01-rotate-and-read) | [Caesar / ROT cipher](../../challenge-types/caesar-cipher/README.md) | Beginner |
| C02 | [Find the period](#c02-find-the-period) | [Vigenère cipher](../../challenge-types/vigenere-cipher/README.md) | Beginner → Intermediate |
| C03 | [Two letters fix the line](#c03-two-letters-fix-the-line) | [Affine cipher](../../challenge-types/affine-cipher/README.md) | Beginner |
| C04 | [Hill climbing beats guessing](#c04-hill-climbing-beats-guessing) | [Monoalphabetic substitution](../../challenge-types/substitution-cipher/README.md) | Intermediate |
| C05 | [Columns move, letters stay](#c05-columns-move-letters-stay) | [Transposition (columnar)](../../challenge-types/transposition-cipher/README.md) | Intermediate |
| C06 | [Which one is it?](#c06-which-one-is-it) | [Frequency analysis and cipher identification](../../challenge-types/frequency-analysis/README.md) | Beginner → Intermediate |
| C07 | [The header gives the key](#c07-the-header-gives-the-key) | [Known-plaintext attack (XOR with file headers)](../../challenge-types/known-plaintext-attack/README.md) | Beginner → Intermediate |
| C08 | [Twenty layers](#c08-twenty-layers) | [Base64 (and nested encodings)](../../challenge-types/base64-encoding/README.md) | Beginner |
| C09 | [Little-endian words](#c09-little-endian-words) | [Hexadecimal and byte order](../../challenge-types/hex-encoding/README.md) | Beginner |
| C10 | [Seven bits](#c10-seven-bits) | [Binary (bit strings)](../../challenge-types/binary-encoding/README.md) | Beginner |
| C11 | [Normalise before you read](#c11-normalise-before-you-read) | [ASCII and Unicode representations](../../challenge-types/unicode-encoding/README.md) | Beginner |
| C12 | [Shuffled alphabet](#c12-shuffled-alphabet) | [Custom encodings (shuffled alphabets)](../../challenge-types/custom-encoding/README.md) | Beginner → Intermediate |
| C13 | [256 tries](#c13-256-tries) | [Single-byte XOR](../../challenge-types/single-byte-xor/README.md) | Beginner |
| C14 | [Hamming finds the key size](#c14-hamming-finds-the-key-size) | [Repeating-key XOR](../../challenge-types/repeating-key-xor/README.md) | Intermediate |
| C15 | [Undo each step](#c15-undo-each-step) | [Bitwise transformation chains](../../challenge-types/bitwise-transforms/README.md) | Beginner → Intermediate |

## C01. Rotate and read

- **Objective:** Recover the shift and the flag from `ciphertext.txt`.
- **Category / type:** Cryptography / Caesar / ROT cipher
- **Files / target:** `public/01/`
- **Tools:** Python or CyberChef
- **Verify:** your flag matches the one `python3 run_all.py 01` prints in `results/s01.txt`.

<details><summary>Hint 1</summary>

How many keys are possible? Try them all.
</details>
<details><summary>Hint 2</summary>

Rank the candidates by how English they look (letter frequencies).
</details>

## C02. Find the period

- **Objective:** Recover the keyword and the flag from `ciphertext.txt`.
- **Category / type:** Cryptography / Vigenère cipher
- **Files / target:** `public/02/`
- **Tools:** Python (IC, chi-squared) or dCode
- **Verify:** your flag matches the one `python3 run_all.py 02` prints in `results/s02.txt`.

<details><summary>Hint 1</summary>

Measure the index of coincidence for each possible key length.
</details>
<details><summary>Hint 2</summary>

Once you know the length, each column is a Caesar cipher.
</details>

## C03. Two letters fix the line

- **Objective:** Recover a, b and the flag.
- **Category / type:** Cryptography / Affine cipher
- **Files / target:** `public/03/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 03` prints in `results/s03.txt`.

<details><summary>Hint 1</summary>

You know the first four plaintext letters.
</details>
<details><summary>Hint 2</summary>

Two equations, two unknowns, but division is a modular inverse.
</details>

## C04. Hill climbing beats guessing

- **Objective:** Recover enough of the alphabet to read the flag.
- **Category / type:** Cryptography / Monoalphabetic substitution
- **Files / target:** `public/04/`
- **Tools:** quipqiup or Python
- **Verify:** your flag matches the one `python3 run_all.py 04` prints in `results/s04.txt`.

<details><summary>Hint 1</summary>

Start from letter frequencies, then improve the key step by step.
</details>
<details><summary>Hint 2</summary>

Score candidate plaintexts with 4-letter groups, not single letters.
</details>

## C05. Columns move, letters stay

- **Objective:** Restore the plaintext and flag.
- **Category / type:** Cryptography / Transposition (columnar)
- **Files / target:** `public/05/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 05` prints in `results/s05.txt`.

<details><summary>Hint 1</summary>

Letter counts look English. What does that tell you?
</details>
<details><summary>Hint 2</summary>

Try each column count and each column order; score by 4-letter groups.
</details>

## C06. Which one is it?

- **Objective:** Identify the three ciphers and assemble the flag.
- **Category / type:** Cryptography / Frequency analysis and cipher identification
- **Files / target:** `public/06/`
- **Tools:** Python (Counter, IC)
- **Verify:** your flag matches the one `python3 run_all.py 06` prints in `results/s06.txt`.

<details><summary>Hint 1</summary>

Compute the index of coincidence of each message.
</details>
<details><summary>Hint 2</summary>

Which message keeps E/T/A on top but shifted?
</details>

## C07. The header gives the key

- **Objective:** Decrypt `secret.png.enc` and read the flag in the image.
- **Category / type:** Cryptography / Known-plaintext attack (XOR with file headers)
- **Files / target:** `public/07/`
- **Tools:** Python, `file`
- **Verify:** your flag matches the one `python3 run_all.py 07` prints in `results/s07.txt`.

<details><summary>Hint 1</summary>

What are the first bytes of every PNG?
</details>
<details><summary>Hint 2</summary>

The key repeats; find its length in c ⊕ header.
</details>

## C08. Twenty layers

- **Objective:** Peel every layer of `blob.txt`.
- **Category / type:** Cryptography / Base64 (and nested encodings)
- **Files / target:** `public/08/`
- **Tools:** Python or CyberChef
- **Verify:** your flag matches the one `python3 run_all.py 08` prints in `results/s08.txt`.

<details><summary>Hint 1</summary>

Decode once. Does the result look familiar?
</details>
<details><summary>Hint 2</summary>

Some layers use `-`/`_` and no padding.
</details>

## C09. Little-endian words

- **Objective:** Recover the flag from `dump.txt`.
- **Category / type:** Cryptography / Hexadecimal and byte order
- **Files / target:** `public/09/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 09` prints in `results/s09.txt`.

<details><summary>Hint 1</summary>

Decode as written first. What do you notice in each group?
</details>
<details><summary>Hint 2</summary>

How does x86 store a 32-bit integer?
</details>

## C10. Seven bits

- **Objective:** Decode `bits.txt`.
- **Category / type:** Cryptography / Binary (bit strings)
- **Files / target:** `public/10/`
- **Tools:** Python or CyberChef
- **Verify:** your flag matches the one `python3 run_all.py 10` prints in `results/s10.txt`.

<details><summary>Hint 1</summary>

Divide the number of bits by 8. Any remainder?
</details>
<details><summary>Hint 2</summary>

How many bits does ASCII really need?
</details>

## C11. Normalise before you read

- **Objective:** Assemble the flag from `message.txt`.
- **Category / type:** Cryptography / ASCII and Unicode representations
- **Files / target:** `public/11/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 11` prints in `results/s11.txt`.

<details><summary>Hint 1</summary>

The message has four parts with different representations.
</details>
<details><summary>Hint 2</summary>

One part looks like letters but isn't ASCII.
</details>

## C12. Shuffled alphabet

- **Objective:** Decode `encoded.txt` using what `encoder.py` tells you.
- **Category / type:** Cryptography / Custom encodings (shuffled alphabets)
- **Files / target:** `public/12/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 12` prints in `results/s12.txt`.

<details><summary>Hint 1</summary>

Read the encoder line by line.
</details>
<details><summary>Hint 2</summary>

Undo the last step first.
</details>

## C13. 256 tries

- **Objective:** Recover the key byte and the flag.
- **Category / type:** Cryptography / Single-byte XOR
- **Files / target:** `public/13/`
- **Tools:** Python or CyberChef
- **Verify:** your flag matches the one `python3 run_all.py 13` prints in `results/s13.txt`.

<details><summary>Hint 1</summary>

There are only 256 possibilities.
</details>
<details><summary>Hint 2</summary>

Score each candidate by how English it looks.
</details>

## C14. Hamming finds the key size

- **Objective:** Recover the key and the flag from `ciphertext.b64`.
- **Category / type:** Cryptography / Repeating-key XOR
- **Files / target:** `public/14/`
- **Tools:** Python or xortool
- **Verify:** your flag matches the one `python3 run_all.py 14` prints in `results/s14.txt`.

<details><summary>Hint 1</summary>

Find the key length first; Hamming distance helps.
</details>
<details><summary>Hint 2</summary>

Each column is a single-byte XOR.
</details>

## C15. Undo each step

- **Objective:** Write `decrypt()` for `encrypt.py` and recover the flag.
- **Category / type:** Cryptography / Bitwise transformation chains
- **Files / target:** `public/15/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 15` prints in `results/s15.txt`.

<details><summary>Hint 1</summary>

What is the inverse of each line?
</details>
<details><summary>Hint 2</summary>

In which order must you apply them?
</details>

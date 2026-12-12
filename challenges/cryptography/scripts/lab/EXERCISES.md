# Cryptography practice exercises

Learner-facing only: **no solutions here.** Exercise C*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/cryptography/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

Exercises C16–C44 use oracle services on `127.0.0.1:60NN` for the types that need one; `--serve` starts them.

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
| C16 | [Four digits are not a key](#c16-four-digits-are-not-a-key) | [Weak key derivation (PIN- and password-derived keys)](../../challenge-types/weak-key-derivation/README.md) | Beginner |
| C17 | [Lego blocks](#c17-lego-blocks) | [AES-ECB block cut-and-paste](../../challenge-types/ecb-cut-and-paste/README.md) | Intermediate |
| C18 | [Halve the work](#c18-halve-the-work) | [Meet-in-the-middle (double encryption)](../../challenge-types/meet-in-the-middle/README.md) | Intermediate |
| C19 | [Same key, same nonce](#c19-same-key-same-nonce) | [Stream cipher key/nonce reuse (CTR, ChaCha20)](../../challenge-types/stream-nonce-reuse/README.md) | Beginner → Intermediate |
| C20 | [Small n, fast factors](#c20-small-n-fast-factors) | [RSA basics and small moduli](../../challenge-types/rsa-small-modulus/README.md) | Beginner |
| C21 | [A key of one](#c21-a-key-of-one) | [Diffie-Hellman with unchecked public keys](../../challenge-types/diffie-hellman-invalid-key/README.md) | Intermediate |
| C22 | [Not really a curve](#c22-not-really-a-curve) | [Elliptic curves: singular curves](../../challenge-types/elliptic-curve-singular/README.md) | Intermediate → Advanced |
| C23 | [Policy to rules](#c23-policy-to-rules) | [Password hashes: wordlists and rules](../../challenge-types/password-cracking-rules/README.md) | Beginner → Intermediate |
| C24 | [Guess the tag](#c24-guess-the-tag) | [MACs with short or truncated tags](../../challenge-types/truncated-mac/README.md) | Beginner |
| C25 | [One nonce, two signatures](#c25-one-nonce-two-signatures) | [ECDSA nonce reuse](../../challenge-types/ecdsa-nonce-reuse/README.md) | Intermediate |
| C26 | [Too few iterations](#c26-too-few-iterations) | [PBKDF2 and slow hashes with weak parameters](../../challenge-types/slow-hash-weak-parameters/README.md) | Beginner → Intermediate |
| C27 | [Ask for something else](#c27-ask-for-something-else) | [Textbook RSA malleability (decryption oracle)](../../challenge-types/rsa-malleability/README.md) | Intermediate |
| C28 | [Neighbours](#c28-neighbours) | [RSA: close primes (Fermat factorisation)](../../challenge-types/rsa-fermat-factoring/README.md) | Beginner → Intermediate |
| C29 | [Shared secrets](#c29-shared-secrets) | [RSA: shared primes across keys (GCD)](../../challenge-types/rsa-shared-primes/README.md) | Beginner |
| C30 | [No modulus needed](#c30-no-modulus-needed) | [RSA: small e without padding (cube root)](../../challenge-types/rsa-small-exponent/README.md) | Beginner |
| C31 | [Two keys, one modulus](#c31-two-keys-one-modulus) | [RSA: common modulus attack](../../challenge-types/rsa-common-modulus/README.md) | Intermediate |
| C32 | [Small d](#c32-small-d) | [RSA: small private exponent (Wiener)](../../challenge-types/rsa-wiener/README.md) | Intermediate |
| C33 | [Three recipients](#c33-three-recipients) | [RSA: Håstad broadcast attack](../../challenge-types/rsa-hastad-broadcast/README.md) | Intermediate |
| C34 | [Smooth operator](#c34-smooth-operator) | [RSA: smooth p−1 (Pollard p−1)](../../challenge-types/rsa-pollard-p-minus-1/README.md) | Intermediate |
| C35 | [Split the group](#c35-split-the-group) | [Discrete log in smooth groups (Pohlig-Hellman)](../../challenge-types/discrete-log-pohlig-hellman/README.md) | Intermediate |
| C36 | [What time is it?](#c36-what-time-is-it) | [Predictable PRNG seeds (time-based)](../../challenge-types/weak-prng-seed/README.md) | Beginner → Intermediate |
| C37 | [Predict the next draw](#c37-predict-the-next-draw) | [Mersenne Twister (MT19937) state recovery](../../challenge-types/mersenne-twister-prediction/README.md) | Intermediate |
| C38 | [Shift register](#c38-shift-register) | [LFSR keystreams (Berlekamp-Massey)](../../challenge-types/lfsr-keystream/README.md) | Intermediate |
| C39 | [Slow is right](#c39-slow-is-right) | [Timing side channels](../../challenge-types/timing-side-channel/README.md) | Intermediate |
| C40 | [The pad was used again](#c40-the-pad-was-used-again) | [Many-time pad (keystream reuse across many messages)](../../challenge-types/many-time-pad/README.md) | Intermediate |
| C41 | [Padding tells](#c41-padding-tells) | [CBC padding oracle](../../challenge-types/cbc-padding-oracle/README.md) | Intermediate → Advanced |
| C42 | [Keep hashing](#c42-keep-hashing) | [Hash length extension](../../challenge-types/hash-length-extension/README.md) | Intermediate |
| C43 | [Birthday party](#c43-birthday-party) | [Hash collisions and the birthday bound](../../challenge-types/hash-collisions-birthday/README.md) | Beginner → Intermediate |
| C44 | [One byte at a time](#c44-one-byte-at-a-time) | [ECB byte-at-a-time (chosen-plaintext)](../../challenge-types/ecb-byte-at-a-time/README.md) | Intermediate |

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

## C16. Four digits are not a key

- **Objective:** Decrypt `flag.enc` (key = SHA-256 of a 4-digit PIN).
- **Category / type:** Cryptography / Weak key derivation (PIN- and password-derived keys)
- **Files / target:** `public/16/`
- **Tools:** Python or bash + openssl
- **Verify:** your flag matches the one `python3 run_all.py 16` prints in `results/s16.txt`.

<details><summary>Hint 1</summary>

How many PINs exist? Can you try all of them?
</details>
<details><summary>Hint 2</summary>

How do you know a decryption is correct without knowing the plaintext? Think about the padding.
</details>

## C17. Lego blocks

- **Objective:** Log in as admin on the profile service.
- **Category / type:** Cryptography / AES-ECB block cut-and-paste
- **Files / target:** `nc 127.0.0.1 6017` (start it with `python3 run_all.py --serve`)
- **Tools:** nc/ncat, Python or pwntools
- **Verify:** your flag matches the one `python3 run_all.py 17` prints in `results/s17.txt`.

<details><summary>Hint 1</summary>

Register a few emails of different lengths and watch the token split into 16-byte blocks.
</details>
<details><summary>Hint 2</summary>

Which block would you need to contain exactly `admin` plus padding?
</details>

## C18. Halve the work

- **Objective:** Recover both keys and decrypt `flag.enc`.
- **Category / type:** Cryptography / Meet-in-the-middle (double encryption)
- **Files / target:** `public/18/`
- **Tools:** Python (PyCryptodome)
- **Verify:** your flag matches the one `python3 run_all.py 18` prints in `results/s18.txt`.

<details><summary>Hint 1</summary>

You have one known plaintext and its ciphertext. What value sits between the two encryptions?
</details>
<details><summary>Hint 2</summary>

Store one side in a dictionary and look the other side up.
</details>

## C19. Same key, same nonce

- **Objective:** Decrypt `flag.txt.enc` using the public report.
- **Category / type:** Cryptography / Stream cipher key/nonce reuse (CTR, ChaCha20)
- **Files / target:** `public/19/`
- **Tools:** xortool-xor or Python
- **Verify:** your flag matches the one `python3 run_all.py 19` prints in `results/s19.txt`.

<details><summary>Hint 1</summary>

What do you get when you XOR a plaintext with its own ciphertext in a stream cipher?
</details>
<details><summary>Hint 2</summary>

Is that useful for any other message encrypted with the same nonce?
</details>

## C20. Small n, fast factors

- **Objective:** Factor n and decrypt all ciphertexts.
- **Category / type:** Cryptography / RSA basics and small moduli
- **Files / target:** `public/20/`
- **Tools:** `factor` or sympy, Python
- **Verify:** your flag matches the one `python3 run_all.py 20` prints in `results/s20.txt`.

<details><summary>Hint 1</summary>

How many bits does n have? Is that a lot for a computer?
</details>
<details><summary>Hint 2</summary>

Once you have p and q, how do you get d?
</details>

## C21. A key of one

- **Objective:** Make the DH server's shared secret predictable and decrypt its reply.
- **Category / type:** Cryptography / Diffie-Hellman with unchecked public keys
- **Files / target:** `nc 127.0.0.1 6021` (start it with `python3 run_all.py --serve`)
- **Tools:** nc/ncat, Python
- **Verify:** your flag matches the one `python3 run_all.py 21` prints in `results/s21.txt`.

<details><summary>Hint 1</summary>

Which public values make A^b easy to predict without knowing b?
</details>
<details><summary>Hint 2</summary>

0 and 1 are refused. What about −1 mod p?
</details>

## C22. Not really a curve

- **Objective:** Find d and decrypt the flag.
- **Category / type:** Cryptography / Elliptic curves: singular curves
- **Files / target:** `public/22/`
- **Tools:** Python or Sage
- **Verify:** your flag matches the one `python3 run_all.py 22` prints in `results/s22.txt`.

<details><summary>Hint 1</summary>

You know two points. How many unknowns are in the curve equation?
</details>
<details><summary>Hint 2</summary>

Compute the discriminant of the curve you recovered. What does zero mean?
</details>

## C23. Policy to rules

- **Objective:** Crack the password and decrypt `flag.enc`.
- **Category / type:** Cryptography / Password hashes: wordlists and rules
- **Files / target:** `public/23/`
- **Tools:** hashcat or John, or Python
- **Verify:** your flag matches the one `python3 run_all.py 23` prints in `results/s23.txt`.

<details><summary>Hint 1</summary>

Which hash is 64 hex characters long?
</details>
<details><summary>Hint 2</summary>

Translate the password policy into word + mask.
</details>

## C24. Guess the tag

- **Objective:** Get the server to accept `role=admin`.
- **Category / type:** Cryptography / MACs with short or truncated tags
- **Files / target:** `nc 127.0.0.1 6024` (start it with `python3 run_all.py --serve`)
- **Tools:** nc/ncat, Python
- **Verify:** your flag matches the one `python3 run_all.py 24` prints in `results/s24.txt`.

<details><summary>Hint 1</summary>

How many different tags can the server produce?
</details>
<details><summary>Hint 2</summary>

Does the server limit your verify attempts?
</details>

## C25. One nonce, two signatures

- **Objective:** Recover the private key and decrypt the flag.
- **Category / type:** Cryptography / ECDSA nonce reuse
- **Files / target:** `public/25/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 25` prints in `results/s25.txt`.

<details><summary>Hint 1</summary>

Compare the r values of the signatures.
</details>
<details><summary>Hint 2</summary>

Write the two signing equations and subtract them.
</details>

## C26. Too few iterations

- **Objective:** Crack the PBKDF2 hash and decrypt `flag.enc`.
- **Category / type:** Cryptography / PBKDF2 and slow hashes with weak parameters
- **Files / target:** `public/26/`
- **Tools:** hashcat, John or Python
- **Verify:** your flag matches the one `python3 run_all.py 26` prints in `results/s26.txt`.

<details><summary>Hint 1</summary>

Read the four parts of the hash string.
</details>
<details><summary>Hint 2</summary>

How many candidates does the policy allow? Is that a lot at 1,000 iterations each?
</details>

## C27. Ask for something else

- **Objective:** Get the flag out of the RSA decryption oracle.
- **Category / type:** Cryptography / Textbook RSA malleability (decryption oracle)
- **Files / target:** `nc 127.0.0.1 6027` (start it with `python3 run_all.py --serve`)
- **Tools:** nc/ncat, Python
- **Verify:** your flag matches the one `python3 run_all.py 27` prints in `results/s27.txt`.

<details><summary>Hint 1</summary>

What happens when you multiply two RSA ciphertexts?
</details>
<details><summary>Hint 2</summary>

Can you disguise c so the server doesn't recognise it, and undo the disguise afterwards?
</details>

## C28. Neighbours

- **Objective:** Factor n and decrypt c in `pub.json`.
- **Category / type:** Cryptography / RSA: close primes (Fermat factorisation)
- **Files / target:** `public/28/`
- **Tools:** Python + gmpy2
- **Verify:** your flag matches the one `python3 run_all.py 28` prints in `results/s28.txt`.

<details><summary>Hint 1</summary>

Read the README: how was q chosen?
</details>
<details><summary>Hint 2</summary>

If p ≈ q, where is (p+q)/2 compared with √n?
</details>

## C29. Shared secrets

- **Objective:** Factor the target modulus and decrypt c.
- **Category / type:** Cryptography / RSA: shared primes across keys (GCD)
- **Files / target:** `public/29/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 29` prints in `results/s29.txt`.

<details><summary>Hint 1</summary>

What does gcd(n_a, n_b) > 1 mean?
</details>
<details><summary>Hint 2</summary>

Compare the target modulus with all the others.
</details>

## C30. No modulus needed

- **Objective:** Recover m from c.
- **Category / type:** Cryptography / RSA: small e without padding (cube root)
- **Files / target:** `public/30/`
- **Tools:** Python + gmpy2
- **Verify:** your flag matches the one `python3 run_all.py 30` prints in `results/s30.txt`.

<details><summary>Hint 1</summary>

Compare the sizes of c and n.
</details>
<details><summary>Hint 2</summary>

If no reduction happened, what is c?
</details>

## C31. Two keys, one modulus

- **Objective:** Recover the message without factoring n.
- **Category / type:** Cryptography / RSA: common modulus attack
- **Files / target:** `public/31/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 31` prints in `results/s31.txt`.

<details><summary>Hint 1</summary>

What do the two public keys have in common?
</details>
<details><summary>Hint 2</summary>

Can you combine e1 and e2 linearly to get 1?
</details>

## C32. Small d

- **Objective:** Recover d from the public key and decrypt.
- **Category / type:** Cryptography / RSA: small private exponent (Wiener)
- **Files / target:** `public/32/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 32` prints in `results/s32.txt`.

<details><summary>Hint 1</summary>

Why would e be so large?
</details>
<details><summary>Hint 2</summary>

Look up continued fractions of e/n.
</details>

## C33. Three recipients

- **Objective:** Recover the broadcast message.
- **Category / type:** Cryptography / RSA: Håstad broadcast attack
- **Files / target:** `public/33/`
- **Tools:** Python + gmpy2/sympy
- **Verify:** your flag matches the one `python3 run_all.py 33` prints in `results/s33.txt`.

<details><summary>Hint 1</summary>

Three congruences for the same unknown: which theorem combines them?
</details>
<details><summary>Hint 2</summary>

After combining, is the result reduced at all?
</details>

## C34. Smooth operator

- **Objective:** Factor n and decrypt c.
- **Category / type:** Cryptography / RSA: smooth p−1 (Pollard p−1)
- **Files / target:** `public/34/`
- **Tools:** Python + sympy
- **Verify:** your flag matches the one `python3 run_all.py 34` prints in `results/s34.txt`.

<details><summary>Hint 1</summary>

Read the README: how were primes generated?
</details>
<details><summary>Hint 2</summary>

Fermat's little theorem: when is a^M ≡ 1 mod p?
</details>

## C35. Split the group

- **Objective:** Find x and decrypt the flag.
- **Category / type:** Cryptography / Discrete log in smooth groups (Pohlig-Hellman)
- **Files / target:** `public/35/`
- **Tools:** Python + sympy, or Sage
- **Verify:** your flag matches the one `python3 run_all.py 35` prints in `results/s35.txt`.

<details><summary>Hint 1</summary>

Factor p − 1. What do you notice?
</details>
<details><summary>Hint 2</summary>

Can you solve the problem separately in each small subgroup?
</details>

## C36. What time is it?

- **Objective:** Regenerate the key and decrypt `backup.enc`.
- **Category / type:** Cryptography / Predictable PRNG seeds (time-based)
- **Files / target:** `public/36/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 36` prints in `results/s36.txt`.

<details><summary>Hint 1</summary>

What seed does `encrypt_backup.py` use?
</details>
<details><summary>Hint 2</summary>

How many seconds are there in the day mentioned in the README?
</details>

## C37. Predict the next draw

- **Objective:** Predict the AES key and decrypt `prize.enc`.
- **Category / type:** Cryptography / Mersenne Twister (MT19937) state recovery
- **Files / target:** `public/37/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 37` prints in `results/s37.txt`.

<details><summary>Hint 1</summary>

How many outputs does MT19937 need to reveal its state?
</details>
<details><summary>Hint 2</summary>

Each output is a tempered state word. Can tempering be reversed?
</details>

## C38. Shift register

- **Objective:** Decrypt `flag.pem.enc`.
- **Category / type:** Cryptography / LFSR keystreams (Berlekamp-Massey)
- **Files / target:** `public/38/`
- **Tools:** Python or Sage
- **Verify:** your flag matches the one `python3 run_all.py 38` prints in `results/s38.txt`.

<details><summary>Hint 1</summary>

What do all PEM files start with?
</details>
<details><summary>Hint 2</summary>

How many keystream bits determine a 32-bit LFSR?
</details>

## C39. Slow is right

- **Objective:** Recover the token and get the flag.
- **Category / type:** Cryptography / Timing side channels
- **Files / target:** `nc 127.0.0.1 6039` (start it with `python3 run_all.py --serve`)
- **Tools:** Python or bash
- **Verify:** your flag matches the one `python3 run_all.py 39` prints in `results/s39.txt`.

<details><summary>Hint 1</summary>

Time a few wrong tokens. Now time tokens that differ only in the first character.
</details>
<details><summary>Hint 2</summary>

Fix the characters you have found and move to the next position.
</details>

## C40. The pad was used again

- **Objective:** Read all messages and find the flag.
- **Category / type:** Cryptography / Many-time pad (keystream reuse across many messages)
- **Files / target:** `public/40/`
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 40` prints in `results/s40.txt`.

<details><summary>Hint 1</summary>

Bytes at the same position in every message were XORed with the same key byte.
</details>
<details><summary>Hint 2</summary>

Which character is most common in English text?
</details>

## C41. Padding tells

- **Objective:** Decrypt the flag the server prints.
- **Category / type:** Cryptography / CBC padding oracle
- **Files / target:** `nc 127.0.0.1 6041` (start it with `python3 run_all.py --serve`)
- **Tools:** Python or pwntools
- **Verify:** your flag matches the one `python3 run_all.py 41` prints in `results/s41.txt`.

<details><summary>Hint 1</summary>

In CBC, how does changing a byte of the previous block change the decrypted block?
</details>
<details><summary>Hint 2</summary>

Which plaintext ending is valid padding with only one byte to control?
</details>

## C42. Keep hashing

- **Objective:** Get the server to accept a message containing `admin=true`.
- **Category / type:** Cryptography / Hash length extension
- **Files / target:** `nc 127.0.0.1 6042` (start it with `python3 run_all.py --serve`)
- **Tools:** Python (hash_extender if you have it)
- **Verify:** your flag matches the one `python3 run_all.py 42` prints in `results/s42.txt`.

<details><summary>Hint 1</summary>

What exactly does a SHA-256 digest describe about the hash computation?
</details>
<details><summary>Hint 2</summary>

What bytes does SHA-256 add after your data before the final block?
</details>

## C43. Birthday party

- **Objective:** Submit two different messages whose fast hashes match.
- **Category / type:** Cryptography / Hash collisions and the birthday bound
- **Files / target:** `nc 127.0.0.1 6043` (start it with `python3 run_all.py --serve`)
- **Tools:** Python
- **Verify:** your flag matches the one `python3 run_all.py 43` prints in `results/s43.txt`.

<details><summary>Hint 1</summary>

How many bits is the server's 'fast hash'?
</details>
<details><summary>Hint 2</summary>

How many random inputs until two share a 32-bit value?
</details>

## C44. One byte at a time

- **Objective:** Recover the secret the service appends.
- **Category / type:** Cryptography / ECB byte-at-a-time (chosen-plaintext)
- **Files / target:** `nc 127.0.0.1 6044` (start it with `python3 run_all.py --serve`)
- **Tools:** Python or pwntools
- **Verify:** your flag matches the one `python3 run_all.py 44` prints in `results/s44.txt`.

<details><summary>Hint 1</summary>

Send 1, 2, 3 … bytes and watch when the output grows. What is the block size?
</details>
<details><summary>Hint 2</summary>

If only the last byte of a block is unknown, how many possible blocks are there?
</details>

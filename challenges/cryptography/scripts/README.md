# Cryptography scripts

Tested by `python3 challenges/shared/scripts/tests/run_tests.py` (see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)). Standard library only.

## Pick the right script
| Your task | Script | Command |
|---|---|---|
| Unknown blob: is it just encoded? | shared `encoding_detector.py` | `python3 challenges/shared/scripts/encoding_detector.py blob.txt` |
| Which classical cipher is this? | `classic_solver.py analyze` | `python3 classic_solver.py analyze ct.txt` |
| Letters shifted (Caesar/ROT) | `classic_solver.py caesar` | `python3 classic_solver.py caesar ct.txt` |
| Flat frequencies (Vigenère) | `classic_solver.py vigenere` | `python3 classic_solver.py vigenere ct.txt` |
| `ax+b` / affine | `classic_solver.py affine` | `python3 classic_solver.py affine ct.txt` |
| XOR with one byte | `xor_breaker.py single` | `python3 xor_breaker.py single ct.hex` |
| XOR with a repeating key | `xor_breaker.py repeat` | `python3 xor_breaker.py repeat ct.b64` |
| Encrypted file of a known type / known flag prefix | `xor_breaker.py known` | `python3 xor_breaker.py known file.enc --png -o out.png` · `--plain 'FLAG{'` |
| Hash: what is it, does a wordlist crack it? | shared `hash_identifier.py` | `python3 challenges/shared/scripts/hash_identifier.py <hash> -w wordlist` |
| Flag hidden somewhere in output | shared `flag_search.py` | `python3 challenges/shared/scripts/flag_search.py out.bin --xor` |

Hex and base64 input is detected automatically; use `-` to read stdin.

**Modern crypto (AES, RSA, DH, ECC, PRNGs, oracles): no generic team script.** These attacks depend on the exact bug, so start from the lab solve for the matching type guide and adapt it (each is short and commented):

| Situation | Copy and adapt |
|---|---|
| Recovered a key, need to decrypt IV‖AES-CBC | `lab/solves/common.py` `try_key()` / `aes_cbc_decrypt()` |
| Talk to an `nc` oracle line by line | `lab/solves/common.py` `Remote(port)` (Python) or the `coproc ncat` pattern in any `lab/solves/s17–s27*.sh` |
| Have p for an RSA key, want openssl to decrypt | the last lines of `lab/solves/s28_fermat.sh` (PEM from p, `openssl pkeyutl` raw) |
| Byte-by-byte oracle attacks | `s41_padding_oracle.py`, `s44_ecb_byte_at_a_time.py`, `s39_timing.py` |
| Big-number attacks | `s28`–`s35` (Fermat, gcd, roots, Bézout, Wiener, CRT, p−1, Pohlig-Hellman) |

## Scripts
| Script | What it does | Limitations |
|---|---|---|
| [`classic_solver.py`](classic_solver.py) | IC/letter analysis with a cipher-family guess; Caesar, Vigenère, affine solvers ranked by chi-squared | English plaintext; ~100+ letters; substitution → quipqiup or lab `s04` |
| [`xor_breaker.py`](xor_breaker.py) | Single-byte brute force; repeating-key (Hamming key size, picks the shortest near-best size); key recovery from known plaintext or file headers (PNG/ZIP/PDF/GIF/JPG) | English scoring needs long text; binary plaintext → use `known` |

## Local lab
[`lab/`](lab/): generators and oracle services for 44 crypto challenge types, reference solves (44/44 verified, see [lab/RESULTS.md](lab/RESULTS.md)) and [practice exercises](lab/EXERCISES.md) C01–C44.

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.

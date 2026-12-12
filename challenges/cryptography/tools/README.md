# Cryptography tools

Owner: P2. Type guides: [`../challenge-types/`](../challenge-types/). Tested team scripts: [`../scripts/`](../scripts/README.md).

## First 10 minutes
| Min | Action |
|---|---|
| 0–2 | Read everything given: source (`encrypt.py`, `chall.sage`), `output.txt`, parameters (n, e, c, IV, nonce) |
| 2–4 | Classify: encoding (no key)? classical (letters only)? XOR? block/stream cipher? RSA/DH/ECC (big integers)? hash? |
| 4–6 | Encoding/classical: `python3 challenges/shared/scripts/encoding_detector.py file`, then `classic_solver.py analyze` |
| 6–8 | Look for the **mistake**: reused nonce/key, small e, tiny primes, predictable RNG, unauthenticated mode, oracle service |
| 8–10 | Match the mistake to a type guide; write the solve as a script from the start (you will rerun it) |

## Symptom → type
| You observe | Go to |
|---|---|
| Letters shifted, word lengths kept | [Caesar](../challenge-types/caesar-cipher/README.md) → [Frequency analysis](../challenge-types/frequency-analysis/README.md) |
| Flat letter frequencies, word lengths kept | [Vigenère](../challenge-types/vigenere-cipher/README.md) |
| English IC but no shift fits | [Substitution](../challenge-types/substitution-cipher/README.md) · [Affine](../challenge-types/affine-cipher/README.md) |
| English letter counts, scrambled order | [Transposition](../challenge-types/transposition-cipher/README.md) |
| `[A-Za-z0-9+/=]`, `0x..`, `0101`, `\u00..` | [Base64](../challenge-types/base64-encoding/README.md) · [Hex](../challenge-types/hex-encoding/README.md) · [Binary](../challenge-types/binary-encoding/README.md) · [Unicode](../challenge-types/unicode-encoding/README.md) |
| base64-looking but decodes to junk | [Custom encoding](../challenge-types/custom-encoding/README.md) |
| "XOR" + short key / encrypted file with known type | [Single-byte XOR](../challenge-types/single-byte-xor/README.md) · [Repeating-key XOR](../challenge-types/repeating-key-xor/README.md) · [Known plaintext](../challenge-types/known-plaintext-attack/README.md) |
| `encrypt.py` full of `^ << >> &` | [Bitwise transforms](../challenge-types/bitwise-transforms/README.md) |
| Big integers n, e, c / AES with IV / nonce / oracle service | Modern types: guides being written (lab types 16–44 in [`../scripts/lab/`](../scripts/lab/README.md)) |

## Tool notes
| Tool | Use it for | Install / command | Pitfalls |
|---|---|---|---|
| CyberChef | Fast manual decoding chains; *Magic* for unknown layers | web app (can be run offline) | Don't paste sensitive challenge data into random online copies |
| dCode.fr | Cipher identifier + classical solvers | web | Results are guesses; confirm with statistics |
| quipqiup | Substitution / cryptograms | web | Needs ~50+ letters |
| Python 3 + PyCryptodome | Everything modern: AES/DES/RSA primitives | `pip install pycryptodome` | `Crypto.Util.number` has `long_to_bytes`, `inverse`, `getPrime` |
| gmpy2 / sympy | Big-integer roots, inverses, factoring helpers | `pip install gmpy2 sympy` | `gmpy2.iroot(c, e)` for small-e roots |
| SageMath | Lattices, elliptic curves, discrete logs | docker `sagemath/sagemath` | Heavy; use for ECC/lattice types |
| RsaCtfTool | Tries many RSA attacks automatically | `git clone` + `pip install -r requirements.txt` | Understand which attack worked and write it down |
| factordb.com | Known factorisations of n | web | Only helps if n is already known |
| xortool | XOR key length/key guessing | `pip install xortool` | Statistics need long ciphertexts |
| hashcat / John | Cracking hashes from crypto challenges | `hashcat -m <mode> hash wordlist` | Identify the mode first (`hash_identifier.py`) |

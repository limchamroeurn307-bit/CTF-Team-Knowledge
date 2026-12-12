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
| Key = hash of a PIN/password/date | [Weak key derivation](../challenge-types/weak-key-derivation/README.md) |
| Token length grows in 16s, repeated blocks | [ECB cut-and-paste](../challenge-types/ecb-cut-and-paste/README.md) · [ECB byte-at-a-time](../challenge-types/ecb-byte-at-a-time/README.md) |
| Double encryption with small keys + one known pair | [Meet-in-the-middle](../challenge-types/meet-in-the-middle/README.md) |
| CTR/ChaCha20 with a fixed nonce, several ciphertexts | [Nonce reuse](../challenge-types/stream-nonce-reuse/README.md) · [Many-time pad](../challenge-types/many-time-pad/README.md) |
| `n, e, c`, n small or in factordb | [RSA basics / small n](../challenge-types/rsa-small-modulus/README.md) |
| RSA: `next_prime(p)` · many keys · e = 3 · same n twice · huge e · 3 recipients · smooth primes | [Fermat](../challenge-types/rsa-fermat-factoring/README.md) · [shared primes](../challenge-types/rsa-shared-primes/README.md) · [small e](../challenge-types/rsa-small-exponent/README.md) · [common modulus](../challenge-types/rsa-common-modulus/README.md) · [Wiener](../challenge-types/rsa-wiener/README.md) · [Håstad](../challenge-types/rsa-hastad-broadcast/README.md) · [Pollard p−1](../challenge-types/rsa-pollard-p-minus-1/README.md) |
| RSA decryption service that refuses only c | [RSA malleability](../challenge-types/rsa-malleability/README.md) |
| DH server accepts any A | [DH invalid public key](../challenge-types/diffie-hellman-invalid-key/README.md) |
| `g^x = h mod p`, p−1 smooth | [Pohlig-Hellman](../challenge-types/discrete-log-pohlig-hellman/README.md) |
| Elliptic curve with missing a, b | [Singular curves](../challenge-types/elliptic-curve-singular/README.md) |
| ECDSA signatures with a repeated r | [ECDSA nonce reuse](../challenge-types/ecdsa-nonce-reuse/README.md) |
| Password hash + policy · `pbkdf2_sha256$…` | [Wordlists and rules](../challenge-types/password-cracking-rules/README.md) · [Slow hashes, weak parameters](../challenge-types/slow-hash-weak-parameters/README.md) |
| Tag of 2–4 hex chars · `sha256(secret + msg)` · 32-bit 'fast hash' | [Truncated MAC](../challenge-types/truncated-mac/README.md) · [Length extension](../challenge-types/hash-length-extension/README.md) · [Birthday collisions](../challenge-types/hash-collisions-birthday/README.md) |
| `seed(time())` · 624 random numbers · shift register | [Time seeds](../challenge-types/weak-prng-seed/README.md) · [MT19937](../challenge-types/mersenne-twister-prediction/README.md) · [LFSR](../challenge-types/lfsr-keystream/README.md) |
| Oracle answers `bad padding` · replies slower for better guesses | [Padding oracle](../challenge-types/cbc-padding-oracle/README.md) · [Timing](../challenge-types/timing-side-channel/README.md) |

## Tool notes
| Tool | Use it for | Install / command | Pitfalls |
|---|---|---|---|
| CyberChef | Fast manual decoding chains; *Magic* for unknown layers | web app (can be run offline) | Don't paste sensitive challenge data into random online copies |
| dCode.fr | Cipher identifier + classical solvers | web | Results are guesses; confirm with statistics |
| quipqiup | Substitution / cryptograms | web | Needs ~50+ letters |
| Python 3 + PyCryptodome | Everything modern: AES/DES/RSA primitives | `pip install pycryptodome` | `Crypto.Util.number` has `long_to_bytes`, `inverse`, `getPrime` |
| gmpy2 / sympy | Big-integer roots, inverses, factoring helpers | `pip install gmpy2 sympy` | `gmpy2.iroot(c, e)` for small-e roots |
| SageMath | Lattices, elliptic curves, discrete logs | docker `sagemath/sagemath` | Heavy; use for ECC/lattice types |
| OpenSSL | Decrypt AES/DES with a recovered key; raw RSA with a rebuilt PEM | `openssl enc -d -aes-256-cbc -K <hex> -iv <hex>` · `openssl pkeyutl -decrypt -pkeyopt rsa_padding_mode:none` | DES needs `-provider legacy -provider default` on OpenSSL 3 |
| pwntools | Scripted oracle attacks against `nc` services | `remote(host, port)` | Set `context.log_level = 'error'` to keep output readable |
| RsaCtfTool | Tries many RSA attacks automatically | `git clone` + `pip install -r requirements.txt` | Understand which attack worked and write it down |
| factordb.com | Known factorisations of n | web | Only helps if n is already known |
| xortool | XOR key length/key guessing | `pip install xortool` | Statistics need long ciphertexts |
| hashcat / John | Cracking hashes from crypto challenges | `hashcat -m <mode> hash wordlist` | Identify the mode first (`hash_identifier.py`); in a custom charset `??` is a literal `?`; Django PBKDF2 (`-m 10000`) wants a base64 digest |

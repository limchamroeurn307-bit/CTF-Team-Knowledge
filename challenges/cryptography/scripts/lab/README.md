# Crypto lab (work in progress)

Local, deterministic reproductions of the 44 cryptography challenge types planned for `challenges/cryptography/challenge-types/`, plus reference solves. The same design as the web lab: a type counts as **verified** only when its solve script recovers the expected flag.

**Status:** artifact generators and oracle services exist for all 44 types; **solves 01–15 written and passing (15/15)**; 16–44 still to write. See [RESULTS.md](RESULTS.md) for the latest run.

```bash
python3 run_all.py            # generate public/ artifacts, start services, run every solve that exists
python3 run_all.py 14         # one demo
python3 run_all.py --serve    # practice: generate + start the oracles, then wait (Ctrl+C)
```

| Part | Contents |
|---|---|
| `gen_classical.py` | 01–15: classical ciphers, encodings, XOR |
| `gen_modern.py` | 16–27: AES/DES/ChaCha20/RSA/DH/ECC/hashes/HMAC/signatures/password hashing/padding |
| `gen_attacks.py` | 28–44: RSA attacks, discrete logs, PRNG/LFSR, nonce reuse, … (oracle types are served by `services.py`) |
| `services.py` | TCP oracles on `127.0.0.1:60NN` (ECB profile, DH, truncated HMAC, RSA oracle, timing, padding oracle, length extension, collision, ECB byte-at-a-time) |
| `lablib.py` | shared scoring: chi-squared, index of coincidence, quadgrams (trained on `data/english_corpus.txt`, original text) |
| `flags.py` | fake lab flags only |
| `public/` | generated artifacts (git-ignored; regenerated deterministically) |

Seeded generators (`random.Random(seed)`) make every artifact identical on every machine. Services bind to 127.0.0.1 only.

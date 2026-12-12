# Misc tools

Everyone's category. Type guides: [`../challenge-types/`](../challenge-types/). Tested team scripts: [`../scripts/`](../scripts/README.md).

## First 10 minutes
| Min | Action |
|---|---|
| 0–2 | Read the description twice: misc challenges hide the category in the wording |
| 2–4 | `file` everything; `python3 challenges/shared/scripts/flag_search.py <file>`; text → `encoding_detector.py` |
| 4–7 | Match the shape (table below). Unknown symbols → dcode.fr identifier |
| 7–10 | Network service → connect manually once, then script it from the start |

## Shape → type
| You see | Go to |
|---|---|
| Blob of text, several encodings deep | [Encoding chains](../challenge-types/encoding-chains/README.md) |
| QR/barcode that won't scan | [QR and barcodes](../challenge-types/qr-and-barcodes/README.md) |
| `+-<>[].,`, `Ook.`, whitespace-only, `[]()!+` | [Esoteric languages](../challenge-types/esoteric-languages/README.md) |
| `nc` service with many timed questions | [Programming challenges](../challenge-types/programming-challenges/README.md) |
| Text bigger than it looks, odd copy/paste | [Unicode steganography](../challenge-types/unicode-steganography/README.md) |
| Python `eval` sandbox, blocked words | [Python jail](../challenge-types/python-jail/README.md) |
| Audio: beeps at one pitch · phone keypad tones · 1–2 min warbling | [Morse](../challenge-types/morse-code-audio/README.md) · [DTMF](../challenge-types/dtmf-tones/README.md) · [SSTV](../challenge-types/sstv-images/README.md) (illustrative); hidden spectrogram/LSB data: forensics [audio steganography](../../digital-forensics/challenge-types/audio-steganography/README.md) |
| Blockchain contract address / `.sol` file | [Smart contract storage](../challenge-types/smart-contract-storage/README.md) |
| Docker image / `Dockerfile` | [Docker image layers](../challenge-types/docker-image-layers/README.md) |
| Git repository | See forensics [git history](../../digital-forensics/challenge-types/git-history-forensics/README.md) |
| Maths/number puzzle | [Maths and number theory](../challenge-types/maths-number-theory/README.md) (sequences: OEIS) |
| `nc` service with mazes/graphs and a timer | [Algorithmic challenges](../challenge-types/algorithmic-challenges/README.md) |
| Router/switch/firewall config | [Network configuration](../challenge-types/network-configuration/README.md) |
| One file hides the next, several times | [Multi-stage puzzles](../challenge-types/multi-stage-puzzles/README.md) |

## Tool notes
| Tool | Use it for | Install / key command | Pitfalls |
|---|---|---|---|
| CyberChef | Encodings, compression, transforms | web | *Magic* guesses; confirm each layer |
| dcode.fr | Identify ciphers, codes, esolangs, symbol alphabets | web | Guesses, not proofs |
| tio.run | Run code in hundreds of languages | web | Don't paste secrets |
| pwntools / socket | Scripted interaction with services | `pip install pwntools` | Never eval server text |
| zbarimg / pyzbar / QRazyBox | QR and barcodes | `apt install zbar-tools` | Quiet zone + colours matter |
| Audacity / Sonic Visualiser | Audio spectrograms | GUI | Use a log frequency scale |
| sympy / OEIS | Number theory, sequences | `pip install sympy`; oeis.org | — |
| Foundry (cast/forge) | Smart-contract challenges | `curl -L https://foundry.paradigm.xyz \| bash` | Use the challenge's RPC/chain id |
| dive / docker | Container image layers | `dive image:tag` | Deleted files still exist in lower layers |
| multimon-ng | DTMF, Morse, pagers from audio | `apt install multimon-ng` | Expects 22050 Hz raw input with `-t raw`; give `-t wav` for WAV files |
| sstv / QSSTV | SSTV audio → image | `pip install sstv` · `apt install qsstv` | Sample-rate errors slant the picture |

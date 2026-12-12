# Misc scripts

Tested by `python3 challenges/shared/scripts/tests/run_tests.py` against the lab files and services (see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)). `qr_decode.py` needs Pillow + pyzbar (`apt install libzbar0`); the rest are standard library only.

## Pick the right script
| Your task | Script | Command |
|---|---|---|
| Unknown text: what encoding, peel layers | shared `encoding_detector.py` | `python3 challenges/shared/scripts/encoding_detector.py message.txt` |
| QR/barcode won't scan | `qr_decode.py` | `python3 qr_decode.py badge.png` |
| Weird program text (`+-<>[].,`, `Ook.`) | `esolang.py` | `python3 esolang.py program.txt` |
| Text with hidden/invisible characters | `zero_width.py` | `python3 zero_width.py note.txt` |
| `nc` service asking many questions | `nc_solver_template.py` | `python3 nc_solver_template.py HOST PORT > solve.py`, edit the regex/answer |
| Flag somewhere in a pile of files | shared `flag_search.py` | `python3 challenges/shared/scripts/flag_search.py dir/ -r` |

## Scripts
| Script | What it does | Limitations |
|---|---|---|
| [`qr_decode.py`](qr_decode.py) | Decodes QR/1D codes; retries with inversion, thresholds, upscaling, rotation, quiet zone | Can't rebuild missing finder patterns |
| [`esolang.py`](esolang.py) | Detects Brainfuck / Ook! / Whitespace / JSFuck; runs BF and Ook! with a step limit | Other esolangs: points to tio.run/dcode |
| [`zero_width.py`](zero_width.py) | Lists invisible and look-alike characters; decodes 2-symbol zero-width bits (both mappings) and tag characters | Tool-specific schemes (stegcloak) need their tool |
| [`nc_solver_template.py`](nc_solver_template.py) | Socket loop skeleton: read line → regex → answer → print flag | You adapt the regex and `answer()` |

## Local lab
[`lab/`](lab/): files for 14 types (encodings, QR, esolang, Unicode, Morse and DTMF audio, contract storage, Docker image, number theory, router config, a multi-stage poster) plus three local services (timed arithmetic on 61004, Python jail on 61006, mazes on 61012), verified in [lab/RESULTS.md](lab/RESULTS.md). Practice: [lab/EXERCISES.md](lab/EXERCISES.md).

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.

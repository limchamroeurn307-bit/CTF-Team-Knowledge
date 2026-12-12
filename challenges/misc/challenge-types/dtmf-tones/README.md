# DTMF (telephone keypad tones)

> **Category:** Misc · Audio · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s08_dtmf.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Morse code in audio](../morse-code-audio/README.md) · [Encoding chains (data transformation)](../encoding-chains/README.md)
> **Practice first:** exercise M08 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Each phone key sends two simultaneous sine waves: one row frequency (697–941 Hz) and one column frequency (1209–1477 Hz). Decoding gives digits, `*` and `#`, which then encode the message.
- **Objective:** Recover the key presses, then work out what the digits mean.
- **Concepts:** Dual-tone frequencies, Goertzel/FFT, digit encodings (ASCII codes, multi-tap T9).
- **Typical difficulty:** Beginner.

## Recognition

- Phone-call beeps; spectrogram shows pairs of horizontal lines.
- Two peaks per tone in a spectrum.

## Prerequisites

- Rows 697/770/852/941 Hz, columns 1209/1336/1477(/1633) Hz.
- Digits often encode ASCII (decimal), or letters by multi-tap (`44 = H`).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| multimon-ng | Decode DTMF, Morse (CW), POCSAG and more from audio (not installed in this lab) | `multimon-ng -t wav -a DTMF file.wav` |
| Audacity / Sonic Visualiser | Listen, view waveform and spectrogram, measure durations | GUI |
| dtmf-decoder sites / sox spectrogram | Quick checks | `sox call.wav -n spectrogram` |
| Python + numpy | Envelope, run lengths, FFT/Goertzel when no decoder fits | see the worked example |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <data>` (peels common layers automatically)

## Solving workflow

1. Confirm DTMF (two lines per tone in the spectrogram).
2. Decode the key sequence.
3. Interpret the digits: separators (`*`/`#`), ASCII codes, phone keypad letters.

**If that fails:**
- Very short tones → decrease the analysis window.
- Old phone systems: MF tones (different frequency pairs).

## Worked example (verified in the local lab)

`phonecall.wav`: a sequence of DTMF tones.

Challenge files (`public/08/`): `phonecall.wav`

<!-- BEGIN demo-code s08 -->
_File: `challenges/misc/scripts/lab/solves/s08_dtmf.py`_

```python
"""08 DTMF: each key is two sine waves (row + column frequency). Split the audio at the silences, measure the
energy at the 8 DTMF frequencies (Goertzel), pick the strongest row and column."""
import wave
import numpy as np
from common import pub, step, show, done, find_flag

ROWS, COLS = [697, 770, 852, 941], [1209, 1336, 1477]
KEYS = ["123", "456", "789", "*0#"]
w = wave.open(str(pub("08", "phonecall.wav")))
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)
env = np.convolve(np.abs(x), np.ones(80) / 80, mode="same")
on = env > env.max() / 4
edges = np.flatnonzero(np.diff(on.astype(int))) + 1
segs = [(a, b) for a, b in zip(np.r_[0, edges], np.r_[edges, len(on)]) if on[a]]
show("tones", len(segs))


def power(seg, f):                      # Goertzel algorithm: energy of one frequency
    k = 2 * np.cos(2 * np.pi * f / sr); s1 = s2 = 0.0
    for v in seg:
        s1, s2 = v + k * s1 - s2, s1
    return s1 * s1 + s2 * s2 - k * s1 * s2


digits = ""
for a, b in segs:
    seg = x[a:b]
    r = max(range(4), key=lambda i: power(seg, ROWS[i])); c = max(range(3), key=lambda i: power(seg, COLS[i]))
    digits += KEYS[r][c]
show("keys pressed", digits[:40] + "...")
step("'*' separates decimal ASCII codes, '#' ends the message")
text = "".join(chr(int(n)) for n in digits.rstrip("#").split("*"))
show("decoded", text)
done(find_flag(text))
```
<!-- END demo-code s08 -->

Output of the verified run:

<!-- BEGIN demo-output s08 -->
```text
$ python3 solves/s08_dtmf.py
tones: 107
    keys pressed: 70*76*65*71*123*101*118*101*114*121*95*1...
[*] '*' separates decimal ASCII codes, '#' ends the message
    decoded: FLAG{every_key_has_two_tones}
[+] FLAG: FLAG{every_key_has_two_tones}
```
<!-- END demo-output s08 -->

**Why it works:** each tone's strongest row and column frequency give a key; `*` separates decimal ASCII codes and `#` ends the message.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s08 -->
_File: `challenges/misc/scripts/lab/solves/s08_dtmf.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 08 DTMF from a Kali terminal. Usual tool: `multimon-ng -t wav -a DTMF phonecall.wav` (not installed here).
# Verified path: numpy FFT per tone picks the row and column frequency; bash turns '70*76*...#' into text.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=08; W=../public/$N/phonecall.wav
python3 - $W > /tmp/keys$N <<'PY'
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
on = np.convolve(np.abs(x), np.ones(80) / 80, "same") > np.abs(x).max() / 4
e = np.flatnonzero(np.diff(on.astype(int))) + 1
R, C, K = [697, 770, 852, 941], [1209, 1336, 1477], ["123", "456", "789", "*0#"]
out = ""
for a, b in zip(np.r_[0, e], np.r_[e, len(on)]):
    if not on[a]: continue
    sp = np.abs(np.fft.rfft(x[a:b])); f = np.fft.rfftfreq(b - a, 1 / sr); amp = lambda hz: sp[np.argmin(abs(f - hz))]
    out += K[max(range(4), key=lambda i: amp(R[i]))][max(range(3), key=lambda i: amp(C[i]))]
print(out)
PY
cut -c1-40 /tmp/keys$N
tr -d '#' < /tmp/keys$N | tr '*' '\n' | while read -r n; do printf "\\x$(printf %02x $n)"; done | xargs -0 printf '%b\n' | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s08 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s08 -->
```text
$ bash solves/s08_dtmf.sh
70*76*65*71*123*101*118*101*114*121*95*1
FLAG{every_key_has_two_tones}
[+] FLAG: FLAG{every_key_has_two_tones}
```
<!-- END demo-kali-output s08 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Taking only the strongest single frequency (you need one row + one column).
- Splitting tones by fixed time instead of at the silences.

### Advanced techniques and variations

- Multi-tap and T9 letter encodings.
- DTMF hidden under music: band-pass 650–1500 Hz first.

## Quick reference

| Clue / situation | First action |
|---|---|
| Phone beeps | DTMF decoder → digits → decode digits |

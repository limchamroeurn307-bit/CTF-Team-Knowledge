# Morse code in audio

> **Category:** Misc · Audio · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s07_morse_audio.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [DTMF (telephone keypad tones)](../dtmf-tones/README.md) · [SSTV (slow-scan television) audio](../sstv-images/README.md) · [Multi-stage puzzles](../multi-stage-puzzles/README.md)
> **Practice first:** exercise M07 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A single tone switched on and off: short = dot, long (3×) = dash; gaps of 1, 3 and 7 units separate symbols, letters and words.
- **Objective:** Turn the audio into dots and dashes, then into text.
- **Concepts:** Timing in units, envelope detection, the Morse table (no lowercase, no braces).
- **Typical difficulty:** Beginner.

## Recognition

- Beeping audio at one pitch; a waveform of blocks of two lengths.
- Text of `.`/`-` (or `di`/`dah`, `0`/`1`) characters.

## Prerequisites

- Morse has letters, digits and some punctuation only: flags are usually rebuilt from the decoded words.
- Speed varies; measure the shortest tone as one unit.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Audacity / Sonic Visualiser | Listen, view waveform and spectrogram, measure durations | GUI |
| multimon-ng | Decode DTMF, Morse (CW), POCSAG and more from audio (not installed in this lab) | `multimon-ng -t wav -a DTMF file.wav` |
| morsecode.world / CyberChef 'From Morse Code' | Audio or text decoders (online) | upload or paste |
| Python + numpy | Envelope, run lengths, FFT/Goertzel when no decoder fits | see the worked example |

### Scripts and automation

- `challenges/shared/scripts/encoding_detector.py <data>` (peels common layers automatically)

## Solving workflow

1. Look at the waveform: one pitch, two tone lengths → Morse.
2. Decode with a tool, or measure tone and gap lengths in units.
3. Map symbols to letters; rebuild the flag format the challenge asks for.

**If that fails:**
- Two pitches → binary data or FSK, not Morse.
- Hidden in noise → band-pass filter around the tone frequency first.

## Worked example (verified in the local lab)

`beacon.wav`: a 700 Hz Morse beacon with a little noise; the README gives the flag format.

Challenge files (`public/07/`): `README.txt`, `beacon.wav`

<!-- BEGIN demo-code s07 -->
_File: `challenges/misc/scripts/lab/solves/s07_morse_audio.py`_

```python
"""07 Morse in audio: turn the tone into an on/off envelope, measure run lengths in 'units' (the shortest
tone = one dot), classify dots/dashes and gaps, then look the letters up."""
import wave
import numpy as np
from common import pub, step, show, done, find_flag

MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
         "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
         "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y", "--..": "Z", "-----": "0", ".----": "1", "..---": "2",
         "...--": "3", "....-": "4", ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9", "..--.-": "_", "-...-": "="}
w = wave.open(str(pub("07", "beacon.wav")))
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)
env = np.convolve(np.abs(x), np.ones(sr // 100) / (sr // 100), mode="same")        # 10 ms moving average
on = env > env.max() / 3
edges = np.flatnonzero(np.diff(on.astype(int))) + 1
runs = [(bool(on[a]), b - a) for a, b in zip(np.r_[0, edges], np.r_[edges, len(on)])]
unit = min(n for state, n in runs if state)
show("sample rate / unit", f"{sr} Hz / {unit / sr * 1000:.0f} ms")
step("on: <2 units = dot, else dash · off: <2 intra-letter, <5 letter gap, else word gap")
code, letters = "", []
for state, n in runs[1:]:
    u = n / unit
    if state:
        code += "." if u < 2 else "-"
    elif u >= 2 and code:
        letters.append(MORSE.get(code, "?")); code = ""
        if u >= 5:
            letters.append(" ")
if code:
    letters.append(MORSE.get(code, "?"))
text = "".join(letters).strip()
show("decoded", text)
done(find_flag("FLAG{" + text.lower() + "}"))
```
<!-- END demo-code s07 -->

Output of the verified run:

<!-- BEGIN demo-output s07 -->
```text
$ python3 solves/s07_morse_audio.py
sample rate / unit: 8000 Hz / 64 ms
[*] on: <2 units = dot, else dash · off: <2 intra-letter, <5 letter gap, else word gap
    decoded: DITS_AND_DAHS_CARRY_THE_MESSAGE
[+] FLAG: FLAG{dits_and_dahs_carry_the_message}
```
<!-- END demo-output s07 -->

**Why it works:** the shortest tone is one unit; tones under two units are dots, and silences of three and seven units mark letters and words.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s07 -->
_File: `challenges/misc/scripts/lab/solves/s07_morse_audio.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 07 Morse audio from a Kali terminal. Usual tools: listen/look in Audacity, or `multimon-ng -t wav -a MORSE_CW`
# (not installed here). Verified path: sox/ffmpeg aren't Morse decoders, so a numpy envelope turns the tones into
# dots/dashes, and a bash lookup table turns those into letters.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=07; W=../public/$N/beacon.wav
ffprobe -hide_banner $W 2>&1 | grep Stream
python3 - $W > /tmp/code$N <<'PY'
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.abs(np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float))
on = np.convolve(x, np.ones(sr // 100) / (sr // 100), "same") > x.max() / 4
e = np.flatnonzero(np.diff(on.astype(int))) + 1; runs = [(on[a], b - a) for a, b in zip(np.r_[0, e], np.r_[e, len(on)])][1:]
u = min(n for s, n in runs if s); out = ""
for s, n in runs:
    out += ("." if n < 2 * u else "-") if s else ("" if n < 2 * u else (" " if n < 5 * u else " / "))
print(out)
PY
cat /tmp/code$N
declare -A M=([.-]=A [-...]=B [-.-.]=C [-..]=D [.]=E [..-.]=F [--.]=G [....]=H [..]=I [.---]=J [-.-]=K [.-..]=L [--]=M [-.]=N [---]=O [.--.]=P [--.-]=Q [.-.]=R [...]=S [-]=T [..-]=U [...-]=V [.--]=W [-..-]=X [-.--]=Y [--..]=Z [-----]=0 [.----]=1 [..---]=2 [...--]=3 [....-]=4 [.....]=5 [-....]=6 [--...]=7 [---..]=8 [----.]=9 [..--.-]=_ [-...-]==)
msg=""; for c in $(cat /tmp/code$N); do [ "$c" = / ] && msg+=" " || msg+="${M[$c]}"; done
msg=${msg% }                                      # the trailing silence reads as a word gap
echo "FLAG{${msg,,}}" | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s07 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s07 -->
```text
$ bash solves/s07_morse_audio.sh
Stream #0:0: Audio: pcm_s16le ([1][0][0][0] / 0x0001), 8000 Hz, 1 channels, s16, 128 kb/s
-.. .. - ... ..--.- .- -. -.. ..--.- -.. .- .... ... ..--.- -.-. .- .-. .-. -.-- ..--.- - .... . ..--.- -- . ... ... .- --. . / 
FLAG{dits_and_dahs_carry_the_message}
[+] FLAG: FLAG{dits_and_dahs_carry_the_message}
```
<!-- END demo-kali-output s07 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Expecting braces or lowercase in Morse.
- Using absolute durations instead of units.

### Advanced techniques and variations

- Farnsworth timing (long gaps, fast characters): classify gaps relative to each other.
- Morse in images (blinking LEDs, video frames).

## Quick reference

| Clue / situation | First action |
|---|---|
| Beeps, one pitch, two lengths | Morse |

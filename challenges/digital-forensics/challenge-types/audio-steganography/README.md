# Audio steganography and spectrograms

> **Category:** Digital Forensics · Steganography · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s16_audio_steganography.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [LSB steganography in images](../lsb-steganography/README.md) · [Metadata analysis (EXIF and document properties)](../metadata-analysis/README.md)
> **Practice first:** exercise F16 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Audio hides data visually (text or images drawn in the spectrogram) or in the samples themselves (LSBs, phase, echo). Look at it first, then extract bits.
- **Objective:** Render the spectrogram, read anything drawn there, and extract hidden bits from the samples.
- **Concepts:** Spectrograms (time × frequency), PCM samples, LSB embedding, bit order.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- `.wav`/`.flac`/`.mp3` that sounds like noise, beeps or static.
- High-frequency hiss over normal audio; challenge title mentions 'look', 'see', 'listen closely'.

## Prerequisites

- WAV PCM 16-bit: each sample is a little-endian int16.
- Spectrogram: y = frequency, x = time, brightness = energy.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Sonic Visualiser / Audacity | Spectrogram view (Audacity: track menu → Spectrogram) | GUI |
| sox / ffmpeg | Spectrogram images from the shell | `sox a.wav -n spectrogram -o s.png` · `ffmpeg -lavfi showspectrumpic` |
| tesseract | OCR the text you see (optional) | `tesseract s.png - --psm 7` |
| stegolsb / deepsound / steghide | Common audio stego tools (wav LSB, DeepSound containers, steghide in wav) | `stegolsb wavsteg -r -i a.wav -o out -n 1 -b 100` |

### Scripts and automation

- `challenges/digital-forensics/scripts/stego_check.py image` (type, appended data, metadata, LSB text)

## Solving workflow

1. Listen and look: spectrogram over the full frequency range (also zoom 15–22 kHz).
2. Check metadata (`exiftool`) and appended data.
3. Try LSB extraction (1–2 bits per sample, both bit orders).
4. Try known tools (steghide with a found password, DeepSound for its signature).

**If that fails:**
- Morse/DTMF/SSTV sounds → misc audio guides.
- Stereo tricks: subtract left and right channels.

## Worked example (verified in the local lab)

`transmission.wav`: 8 s of tones. The spectrogram shows a key; the samples' least significant bits carry XOR-encrypted data.

Challenge files (`public/16/`): `transmission.wav`

<!-- BEGIN demo-code s16 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s16_audio_steganography.py`_

```python
"""16 Audio steganography: look at the spectrogram (ffmpeg draws it, tesseract reads the text), then pull the
least significant bit of every sample and XOR the bytes with the key the picture showed."""
import re
import wave
import numpy as np
from PIL import Image
from common import pub, sh, workdir, step, show, done, find_flag

wav = pub("16", "transmission.wav")
w = wave.open(str(wav))
show("format", f"{w.getnchannels()} channel, {w.getsampwidth() * 8}-bit, {w.getframerate()} Hz, {w.getnframes() / w.getframerate():.1f} s")
d = workdir()
step("Spectrogram 2.5-15.5 kHz (ffmpeg showspectrumpic), threshold, OCR with tesseract")
sh(f"ffmpeg -loglevel error -y -i {wav} -lavfi 'showspectrumpic=s=1600x400:legend=0:color=intensity:scale=log:start=2500:stop=15500:drange=60' {d}/spec.png")
im = np.array(Image.open(d / "spec.png").convert("L")).astype(float)
Image.fromarray(np.where(im > np.percentile(im, 85), 0, 255).astype("uint8")).resize((800, 200)).save(d / "spec_bw.png")
text = sh(f"tesseract {d}/spec_bw.png - --psm 7 2>/dev/null").strip()
show("spectrogram text", text)
key = re.search(r"KEY:\s*(\S+)", text).group(1).encode()
step("LSB of each 16-bit sample, 8 bits per byte (MSB first), XOR with the key")
w.rewind()
samples = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
bits = samples[:8 * 64] & 1
raw = bytes(int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8))
plain = bytes(c ^ key[i % len(key)] for i, c in enumerate(raw))
show("decoded", plain.split(b"\n")[0])
done(find_flag(plain))
```
<!-- END demo-code s16 -->

Output of the verified run:

<!-- BEGIN demo-output s16 -->
```text
$ python3 solves/s16_audio_steganography.py
format: 1 channel, 16-bit, 44100 Hz, 8.0 s
[*] Spectrogram 2.5-15.5 kHz (ffmpeg showspectrumpic), threshold, OCR with tesseract
    spectrogram text: KEY: BLUEWHALE
[*] LSB of each 16-bit sample, 8 bits per byte (MSB first), XOR with the key
    decoded: b'FLAG{look_and_listen_to_the_bits}'
[+] FLAG: FLAG{look_and_listen_to_the_bits}
```
<!-- END demo-output s16 -->

**Why it works:** drawing text in the 3–15 kHz band shows it in any spectrogram; the payload bits only change sample values by 1, inaudibly.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s16 -->
_File: `challenges/digital-forensics/scripts/lab/solves/s16_audio_steganography.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 16 Audio stego from a Kali terminal: ffmpeg draws the spectrogram (sox -n spectrogram works too), ImageMagick
# thresholds it, tesseract reads the key; the LSBs of the samples are pulled with a short python3 one-liner.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=16; W=../public/$N/transmission.wav
ffprobe -hide_banner $W 2>&1 | grep -E 'Duration|Stream'
ffmpeg -loglevel error -y -i $W -lavfi 'showspectrumpic=s=1600x400:legend=0:color=intensity:scale=log:start=2500:stop=15500:drange=60' /tmp/spec$N.png
convert /tmp/spec$N.png -colorspace gray -auto-level -threshold 40% -negate -resize 800x200! /tmp/spec$N.bw.png
key=$(tesseract /tmp/spec$N.bw.png - --psm 7 2>/dev/null | grep -oP 'KEY:\s*\K\S+'); echo "[*] spectrogram says KEY: $key"
python3 -c "import wave,sys; w=wave.open(sys.argv[1]); s=w.readframes(512); b=[s[i] & 1 for i in range(0, len(s), 2)]
k=sys.argv[2].encode(); raw=bytes(int(''.join(map(str, b[i:i+8])), 2) for i in range(0, len(b), 8))
print(bytes(c ^ k[i % len(k)] for i, c in enumerate(raw)).split(b'\n')[0].decode(errors='replace'))" $W "$key" | tee /tmp/f$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f$N | head -1)"
```
<!-- END demo-kali s16 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s16 -->
```text
$ bash solves/s16_audio_steganography.sh
Duration: 00:00:08.00, bitrate: 705 kb/s
  Stream #0:0: Audio: pcm_s16le ([1][0][0][0] / 0x0001), 44100 Hz, 1 channels, s16, 705 kb/s
[*] spectrogram says KEY: BLUEWHALE
FLAG{look_and_listen_to_the_bits}
[+] FLAG: FLAG{look_and_listen_to_the_bits}
```
<!-- END demo-kali-output s16 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Looking at the waveform instead of the spectrogram.
- Default spectrogram range cutting off high frequencies.

### Advanced techniques and variations

- Phase coding and echo hiding (need the original or statistics).
- MP3 stego (mp3stego) survives re-encoding differently.

## Quick reference

| Clue / situation | First action |
|---|---|
| Noise/tones audio | Spectrogram first |
| Nothing visible | LSBs of samples |

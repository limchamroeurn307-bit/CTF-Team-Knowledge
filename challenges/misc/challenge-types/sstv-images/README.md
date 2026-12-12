# SSTV (slow-scan television) audio

> **Category:** Misc · Audio · **Difficulty:** Beginner · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Morse code in audio](../morse-code-audio/README.md) · [DTMF (telephone keypad tones)](../dtmf-tones/README.md)

## Overview

- **What:** SSTV sends a picture as audio, line by line, with frequency encoding brightness (1500–2300 Hz). The ISS and radio amateurs use modes like Robot36, Martin M1, Scottie S1, PD120.
- **Objective:** Play the audio into an SSTV decoder and read the resulting image.
- **Concepts:** SSTV modes and VIS header, audio routing, image slant.
- **Typical difficulty:** Beginner (with the right decoder).

## Recognition

- Warbling, rhythmic modem-like sound lasting 30 s to 2 minutes.
- Starts with a leader tone and a short VIS code burst.

## Prerequisites

- The decoder must detect the mode from the VIS header (or you select it).
- Route a WAV into the decoder: virtual audio cable / PulseAudio null sink, or a decoder that reads files.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| QSSTV (Linux) | Decode from an audio input (pavucontrol to route a played file) | `apt install qsstv` |
| RX-SSTV / MMSSTV (Windows) | Classic decoders | GUI |
| Robot36 (Android) | Phone app: hold the phone to the speaker | app |
| sstv (pip) | Command-line decoder for WAV files | `sstv -d file.wav -o out.png` |

### Scripts and automation

- No lab yet: no SSTV encoder/decoder in this environment, so the example is not executed.

## Solving workflow

1. Identify SSTV by sound and spectrogram (stripes between 1100 and 2300 Hz).
2. Decode with `sstv -d` (file) or QSSTV/RX-SSTV with audio routed from the file.
3. Read the image (it may contain the flag or the next stage).
4. If the image is slanted or garbled, force the mode or adjust the sample rate.

**If that fails:**
- Fax (HF weatherfax), APT (NOAA satellites): similar idea, different decoders (fldigi, noaa-apt).
- Image upside down or mirrored: mode or sync issue.

## Worked example (illustrative, not executed)

**Not executed in this repository** (no SSTV tools in the lab). Typical command-line session:

1. `ffprobe signal.wav` → 44.1 kHz mono, 1 min 50 s of warbling audio.
2. `pip install sstv` then `sstv -d signal.wav -o decoded.png` → the tool reports the detected mode (e.g. Martin M1).
3. Open `decoded.png`: the picture shows the flag text.
4. If the image is skewed, re-run with the mode forced or resample the audio to the expected rate.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Recording through a microphone in a noisy room (use a direct audio route).
- Wrong sample rate after conversion (slanted image).

### Advanced techniques and variations

- Mode detection by VIS code bits (1100/1300 Hz).
- Repairing slant by estimating the true sample rate from sync pulses.

## Quick reference

| Clue / situation | First action |
|---|---|
| Warbling 1–2 min audio | SSTV decoder (sstv -d / QSSTV) |

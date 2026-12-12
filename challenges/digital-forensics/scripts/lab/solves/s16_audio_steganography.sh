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

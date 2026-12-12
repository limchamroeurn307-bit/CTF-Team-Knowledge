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

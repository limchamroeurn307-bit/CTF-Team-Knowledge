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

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

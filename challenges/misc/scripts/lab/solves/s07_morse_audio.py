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

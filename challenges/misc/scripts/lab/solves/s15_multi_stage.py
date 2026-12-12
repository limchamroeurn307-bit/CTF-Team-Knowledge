"""15 Multi-stage puzzle: PNG with a ZIP appended -> text in Morse -> base32 -> flag. Identify each stage by
its format, decode, repeat."""
import base64
import io
import zipfile
from common import pub, step, show, done, find_flag

MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
         "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
         "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y", "--..": "Z", "..---": "2", "...--": "3", "....-": "4",
         ".....": "5", "-....": "6", "--...": "7", "-...-": "="}
data = pub("15", "poster.png").read_bytes()
iend = data.find(b"IEND") + 8
show("stage 1", f"PNG ends at {iend}, file is {len(data)} bytes; trailing data starts with {data[iend:iend + 4]!r}")
z = zipfile.ZipFile(io.BytesIO(data[iend:]))
text = z.read("radio_log.txt").decode()
show("stage 2 (zip)", z.namelist())
code = text.splitlines()[1]
show("stage 3 (Morse)", code[:60] + "...")
b32 = "".join(MORSE[c] for c in code.split())
show("Morse -> text (base32 alphabet)", b32)
flag = base64.b32decode(b32).decode()
show("stage 4 (base32)", flag)
done(find_flag(flag))

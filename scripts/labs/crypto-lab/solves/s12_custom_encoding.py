"""12 Custom encoding: base64 with a shuffled alphabet. Map it back to the standard one."""
import base64
import re
from common import pub, step, show, find_flag, done

enc = pub("12", "encoded.txt").strip()
src = pub("12", "encoder.py")
show("encoded", enc)
step("Read the encoder: it base64-encodes, then translates STD -> ALPHABET. Invert the translation")
alphabet = re.search(r'ALPHABET = "([^"]+)"', src).group(1)
std = re.search(r'STD = "([^"]+)"', src).group(1)
show("custom alphabet", alphabet)
standard = enc.translate(str.maketrans(alphabet, std))
show("standard base64", standard)
dec = base64.b64decode(standard + "=" * (-len(standard) % 4))
done(find_flag(dec))

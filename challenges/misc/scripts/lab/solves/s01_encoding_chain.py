"""01 Encoding chains: identify each layer by its alphabet/magic, decode, repeat until readable."""
import base64
import codecs
import zlib
from common import pub, step, show, done, find_flag

data = pub("01", "message.txt").read_bytes().strip()
show("start", data[:60])
step("Layer 1: only A-Z2-7 and '=' -> base32")
data = base64.b32decode(data)
show("after base32", data[:60])
step("Layer 2: only hex digits, but decoding gives junk; reversed it starts with a sensible byte -> reverse, then hex")
data = bytes.fromhex(data.decode()[::-1])
show("after reverse+hex", data[:60])
step("Layer 3: many punctuation characters -> base85")
data = base64.b85decode(data)
show("after base85 (first bytes)", data[:12].hex())
step("Layer 4: starts with 78 da -> zlib")
data = zlib.decompress(data)
show("after zlib", data)
step("Layer 5: braces in place, letters shifted by 13 -> ROT13")
text = codecs.decode(data.decode(), "rot13")
show("result", text)
done(find_flag(text))

"""08 Base64: peel nested layers (standard and URL-safe, with and without padding) until it stops."""
import base64
import binascii
from common import pub, step, show, find_flag, done

data = pub("08", "blob.txt").strip().encode()
show("input length", len(data))
step("Loop: try standard base64, then URL-safe; re-add missing '=' padding each time")
layer = 0
while not find_flag(data):
    padded = data + b"=" * (-len(data) % 4)
    try:
        if b"-" in data or b"_" in data:
            data = base64.urlsafe_b64decode(padded)
            kind = "urlsafe"
        else:
            data = base64.b64decode(padded, validate=True)
            kind = "standard"
    except (binascii.Error, ValueError):
        data = base64.urlsafe_b64decode(padded)
        kind = "urlsafe"
    layer += 1
    if layer <= 3 or find_flag(data):
        print(f"    layer {layer:2d} ({kind:8}) -> {len(data)} bytes: {data[:40]!r}")
show("layers", layer)
done(find_flag(data))

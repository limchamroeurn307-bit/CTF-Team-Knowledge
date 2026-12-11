"""07 Known-plaintext attack: every PNG starts with the same 16 bytes -> XOR reveals the key."""
from common import pub, step, show, find_flag, done

enc = pub("07", "secret.png.enc", "rb")
show("first 16 encrypted bytes", enc[:16].hex())
step("Known plaintext: PNG signature (8 bytes) + IHDR length/type (8 bytes) are fixed for every PNG")
known = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR"
ks = bytes(a ^ b for a, b in zip(enc, known))
show("keystream for bytes 0..15", ks.hex())
step("Find the shortest period consistent with the keystream")
for L in range(1, 17):
    if all(ks[i] == ks[i % L] for i in range(16)):
        break
show("period candidate", L)
step("The 16 known bytes can't prove a period > 8; repeating-key XOR keys are often 12-16 bytes. Test lengths")
for L in range(8, 17):
    key = ks[:L] if L <= 16 else None
    dec = bytes(b ^ key[i % L] for i, b in enumerate(enc))
    ok = dec[12:16] == b"IHDR" and b"IEND" in dec
    print(f"    key length {L:2d}: {'IEND found -> valid PNG' if ok else '-'}")
    if ok:
        break
show("key", key.hex())
done(find_flag(dec))

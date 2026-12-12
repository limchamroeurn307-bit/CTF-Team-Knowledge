"""19 Stream-cipher key/nonce reuse: same key + nonce = same keystream, so
flag = flag_ct XOR report_ct XOR report (the published plaintext)."""
from common import pub, step, show, done, find_flag

rep, rep_ct, flag_ct = pub("19", "report.json", "rb"), pub("19", "report.json.enc", "rb"), pub("19", "flag.txt.enc", "rb")
step("keystream = report XOR report.enc (known plaintext)")
ks = bytes(a ^ b for a, b in zip(rep, rep_ct))
show("keystream bytes", len(ks))
pt = bytes(a ^ b for a, b in zip(flag_ct, ks))
show("flag.txt", pt)
done(find_flag(pt))

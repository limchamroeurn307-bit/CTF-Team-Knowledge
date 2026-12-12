"""07 Archive password cracking: try a wordlist against the encrypted ZIP (zip2john + john works the same way)."""
import zipfile
from common import pub, step, show, done, find_flag

z = zipfile.ZipFile(pub("07", "backup.zip"))
info = z.infolist()[0]
show("member", f"{info.filename} (encrypted: {bool(info.flag_bits & 1)}, method {info.compress_type})")
words = pub("07", "wordlist.txt").read_text().split()
step(f"Dictionary attack with {len(words)} words (ZipCrypto: a wrong password usually fails the CRC check)")
for i, w in enumerate(words, 1):
    try:
        data = z.read(info, pwd=w.encode())
    except Exception:
        continue
    if find_flag(data):
        show("password", f"{w} (attempt {i})")
        show("content", data.decode().strip())
        break
done(find_flag(data))

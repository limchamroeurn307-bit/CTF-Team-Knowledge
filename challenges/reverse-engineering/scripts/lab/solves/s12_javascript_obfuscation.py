"""12 Obfuscated JavaScript: a rotated array of hex-escaped base64 pieces is joined and eval'd. Undo the rotation
and the base64 statically, read stage 2, invert its check."""
import base64
import re
from common import pub, sh, step, show, done, find_flag

js = pub("12", "checker.js").read_text()
arr = [bytes(s, "ascii").decode("unicode_escape") for s in re.findall(r"'((?:\\x[0-9a-f]{2})+)'", js.split("];")[0])]
n = int(re.search(r"\}\(_0x3f9a,(\d+)\)\)", js).group(1))
show("array pieces / rotation count", f"{len(arr)} / {n} (the loop runs n-1 times)")
for _ in range(n - 1):
    arr.append(arr.pop(0))
stage2 = base64.b64decode("".join(arr)).decode()
step("Stage 2 (what eval() would run):")
print("    " + stage2.replace("\n", "\n    ").rstrip())
key = [int(x) for x in re.search(r"const k = \[([^\]]*)\]", stage2).group(1).split(",")]
target = bytes.fromhex(re.search(r'const t = "([0-9a-f]+)"', stage2).group(1))
flag = "".join(chr(t ^ key[i % len(key)] ^ i) for i, t in enumerate(target))
show("check", sh(f"node {pub('12', 'checker.js')} '{flag}'").strip())
done(find_flag(flag))

"""09 Log analysis: find the brute-force source, the account it broke into, and what it ran next."""
import base64
import re
from collections import Counter
from common import pub, step, show, done, find_flag

log = pub("09", "auth.log").read_text().splitlines()
step("Failed logins per source IP")
fails = Counter(re.search(r"from (\S+)", l).group(1) for l in log if "Failed password" in l)
show("top", fails.most_common(3))
attacker = fails.most_common(1)[0][0]
step(f"Successful logins from {attacker}")
ok = [l for l in log if "Accepted" in l and attacker in l]
print("    " + "\n    ".join(ok))
user = re.search(r"for (\S+) from", ok[0]).group(1)
step(f"Commands run by '{user}' afterwards (sudo lines)")
cmds = [l for l in log if "sudo:" in l and f" {user} :" in l]
print("    " + "\n    ".join(cmds))
b64 = re.search(r"echo (\S+) \| base64 -d", cmds[0]).group(1)
dec = base64.b64decode(b64).decode()
show("decoded command", dec)
done(find_flag(dec))

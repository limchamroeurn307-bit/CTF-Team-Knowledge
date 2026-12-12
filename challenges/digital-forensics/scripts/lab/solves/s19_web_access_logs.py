"""19 Web server access logs: find the noisy client, follow it from scanning (Nikto) to SQL injection (sqlmap)
to a web shell, and URL-decode the commands it ran."""
import base64
import collections
import re
from urllib.parse import unquote
from common import pub, step, show, done, find_flag

lines = pub("19", "access.log").read_text().splitlines()
rx = re.compile(r'(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\d+) "[^"]*" "([^"]*)"')
recs = [rx.match(l).groups() for l in lines]
show("requests", len(recs))
show("top client IPs", collections.Counter(r[0] for r in recs).most_common(3))
ip = collections.Counter(r[0] for r in recs if r[4].startswith(("4", "5"))).most_common(1)[0][0]
step(f"Everything from {ip}")
for addr, ts, method, path, status, size, ua in recs:
    if addr == ip:
        print(f"    {ts[12:20]} {status} {method:4} {unquote(path)[:80]:80} {ua.split('/')[0][:12]}")
step("Commands sent to the web shell (?c=...)")
flag = None
for addr, ts, method, path, *_ in recs:
    if addr == ip and "?c=" in path:
        cmd = unquote(path.split("?c=")[1])
        m = re.search(r"echo (\S+) \| base64 -d", cmd)
        extra = f"  -> {base64.b64decode(m.group(1)).decode()}" if m else ""
        print(f"    {cmd}{extra}")
        flag = flag or (find_flag(base64.b64decode(m.group(1)).decode()) if m else None)
done(flag)

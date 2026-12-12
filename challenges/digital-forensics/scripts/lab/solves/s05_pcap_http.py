"""05 PCAP / HTTP: list the HTTP requests, export the transferred objects, open the interesting one."""
import gzip
from common import pub, workdir, sh, step, show, done, find_flag

f = pub("05", "traffic.pcap")
w = workdir()
step("Conversation overview: who talked to whom")
print("    " + sh(f"tshark -r {f} -q -z conv,tcp 2>/dev/null | sed -n '6,9p'").strip().replace("\n", "\n    "))
step("HTTP requests (host, URI, user agent)")
print("    " + sh(f"tshark -r {f} -Y http.request -T fields -e ip.src -e http.host -e http.request.uri -e http.user_agent 2>/dev/null").strip().replace("\n", "\n    "))
step("Export HTTP objects (Wireshark: File > Export Objects > HTTP)")
sh(f"tshark -r {f} --export-objects http,{w}/objects 2>/dev/null")
show("exported", sorted(p.name for p in (w / "objects").iterdir()))
gz = (w / "objects" / "secret.txt.gz").read_bytes()
show("file type", sh(f"file {w}/objects/secret.txt.gz").split(":", 1)[1])
txt = gzip.decompress(gz).decode()
show("decompressed (first lines)", "\n".join(txt.splitlines()[:2]))
done(find_flag(txt))

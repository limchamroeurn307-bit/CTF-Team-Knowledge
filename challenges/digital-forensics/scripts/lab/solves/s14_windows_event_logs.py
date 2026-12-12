"""14 Windows event logs (wevtutil XML export): count events by ID, follow the brute force (4625 -> 4624),
the persistence (4720, 4732, 7045), then decode the PowerShell -enc command from Script Block Logging (4104)."""
import base64
import collections
import re
import xml.etree.ElementTree as ET
from common import pub, step, show, done, find_flag

NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
evs = ET.parse(pub("14", "events.xml")).getroot().findall("e:Event", NS)
rows = []
for e in evs:
    sysn = e.find("e:System", NS)
    data = {d.get("Name"): d.text for d in e.findall("e:EventData/e:Data", NS)}
    rows.append((sysn.find("e:TimeCreated", NS).get("SystemTime")[:19], int(sysn.find("e:EventID", NS).text), data))
show("events by ID", dict(sorted(collections.Counter(r[1] for r in rows).items())))
fails = collections.Counter(r[2].get("IpAddress") for r in rows if r[1] == 4625)
show("4625 failed logons by source IP", dict(fails))
step("Timeline of the interesting IDs")
for t, eid, d in rows:
    if eid in (4624, 4720, 4732, 7045, 4104, 1102) and d.get("TargetUserName") != "j.doe":
        brief = {k: (v[:60] + "...") if v and len(v) > 60 else v for k, v in d.items()}
        print(f"    {t}  {eid}  {brief}")
block = next(d["ScriptBlockText"] for _, eid, d in rows if eid == 4104)
enc = re.search(r"-enc\s+(\S+)", block).group(1)
cmd = base64.b64decode(enc).decode("utf-16-le")
step("-enc = base64 of UTF-16LE text")
show("decoded command", cmd)
done(find_flag(cmd))

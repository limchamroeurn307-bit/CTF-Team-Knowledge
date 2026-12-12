"""20 CloudTrail: group API calls by source IP and user agent, isolate the calls made with the leaked key from an
unusual IP, and read their requestParameters (CloudTrail records them, secrets included)."""
import collections
import json
from common import pub, step, show, done, find_flag

recs = json.loads(pub("20", "cloudtrail.json").read_text())["Records"]
show("records", len(recs))
show("(sourceIPAddress, userAgent) pairs", collections.Counter((r["sourceIPAddress"], r["userAgent"].split()[0]) for r in recs).most_common())
odd = [r for r in recs if not r["sourceIPAddress"].startswith("10.")]
step(f"Calls from outside the VPC ({odd[0]['sourceIPAddress']})")
flag = None
for r in odd:
    print(f"    {r['eventTime']}  {r['eventSource'].split('.')[0]:10} {r['eventName']:28} {r.get('errorCode', 'ok'):12} {json.dumps(r['requestParameters'])[:90]}")
    flag = flag or find_flag(json.dumps(r["requestParameters"]))
done(flag)

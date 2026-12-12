"""12 Public documents: published PDFs and Office files carry metadata (author, software, original file path)
that leaks usernames, internal paths and software versions. Dump it for every file."""
import re
import zipfile
from common import pub, step, show, done, find_flag
import subprocess

docs = sorted(pub("12", "downloads").iterdir())
step("pdfinfo / docProps for every document")
user = None
for d in docs:
    if d.suffix == ".pdf":
        info = subprocess.run(["pdfinfo", str(d)], capture_output=True, text=True).stdout
        meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in info.splitlines() if ":" in l) if k.strip() in ("Title", "Author", "Creator", "Producer")}
    else:
        core = zipfile.ZipFile(d).read("docProps/core.xml").decode()
        meta = dict(re.findall(r"<(?:dc|cp):(creator|lastModifiedBy|title)>([^<]*)<", core))
    print(f"    {d.name}: {meta}")
    for v in meta.values():
        m = re.search(r"C:\\+Users\\+([^\\]+)\\", v)
        user = user or (m and m.group(1))
show("username in a Windows path", user)
done(find_flag("FLAG{" + user + "}"))

"""17 PDF forensics: two %%EOF markers mean an incremental update. Cut the file at the first %%EOF to get the
original revision, and decompress its content stream (FlateDecode)."""
import re
import zlib
from common import pub, sh, workdir, step, show, done, find_flag

pdf = pub("17", "report.pdf")
data = pdf.read_bytes()
show("pdfinfo", " | ".join(l for l in sh(f"pdfinfo {pdf}").splitlines() if l.split(":")[0] in ("Producer", "Title", "Author", "Pages")))
show("visible text", sh(f"pdftotext {pdf} -").strip())
eofs = [m.end() for m in re.finditer(rb"%%EOF\n?", data)]
show("%%EOF at", eofs)
show("startxref values", re.findall(rb"startxref\s+(\d+)", data))
d = workdir()
(d / "rev1.pdf").write_bytes(data[:eofs[0]])
step("Revision 1 (everything up to the first %%EOF) is a complete, older PDF")
old = sh(f"pdftotext {d}/rev1.pdf -").strip()
show("revision 1 text", old)
step("Same result by hand: inflate every FlateDecode stream")
for m in re.finditer(rb"stream\n(.*?)\nendstream", data, re.S):
    print("    " + zlib.decompress(m.group(1)).decode())
done(find_flag(old))

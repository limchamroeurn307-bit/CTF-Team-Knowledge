"""15 Email analysis: read the Received chain bottom-up (the first hop is the real origin), compare From,
Reply-To and Return-Path, check SPF/DKIM/DMARC, then extract the attachment safely (no opening)."""
import email
import email.policy
import io
import re
import zipfile
from common import pub, step, show, done, find_flag

msg = email.message_from_bytes(pub("15", "suspicious.eml").read_bytes(), policy=email.policy.default)
step("Received headers, oldest (bottom) first")
for i, h in enumerate(reversed(msg.get_all("Received")), 1):
    print(f"    hop {i}: {' '.join(str(h).split())}")
for k in ("From", "Reply-To", "Return-Path", "Authentication-Results", "X-Mailer", "Message-ID"):
    show(k, " ".join(str(msg[k]).split()))
show("origin IP of the first hop", re.search(r"\[(\d+\.\d+\.\d+\.\d+)\]", str(list(reversed(msg.get_all("Received")))[0])).group(1))
step("MIME parts")
flag = None
for part in msg.walk():
    print(f"    {part.get_content_type():30} {part.get_filename() or ''} {part.get('Content-Transfer-Encoding') or ''}")
    if part.get_filename():
        z = zipfile.ZipFile(io.BytesIO(part.get_payload(decode=True)))
        for n in z.namelist():
            content = z.read(n).decode()
            show(f"  {n} (read from the zip in memory)", content.strip())
            flag = find_flag(content)
done(flag)

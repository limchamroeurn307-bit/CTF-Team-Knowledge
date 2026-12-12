#!/usr/bin/env python3
"""pcap_summary.py - first look at a packet capture with tshark: what to open next.

    python3 pcap_summary.py traffic.pcap
    python3 pcap_summary.py traffic.pcap --export objects/       # also export HTTP/SMB/TFTP/IMF objects

Prints: protocol hierarchy, top TCP/UDP conversations, HTTP requests, DNS query names (flags long
or hex-looking labels = possible exfiltration), cleartext credentials (FTP/HTTP basic/POP/IMAP),
and FLAG{...} found in reassembled TCP streams. Needs tshark (`apt install tshark`).
"""
import argparse
import re
import shutil
import subprocess
import sys
from collections import Counter


def ts(pcap, *args):
    return subprocess.run(["tshark", "-r", pcap, *args], capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pcap")
    ap.add_argument("--export")
    ap.add_argument("--streams", type=int, default=30, help="TCP streams to search for flags")
    a = ap.parse_args()
    if not shutil.which("tshark"):
        sys.exit("tshark not found: apt install tshark")
    print("[protocols]")
    hier = ts(a.pcap, "-q", "-z", "io,phs")
    print("\n".join("  " + l.strip() for l in hier.splitlines() if "frames:" in l)[:1500])
    print("[conversations] (top by bytes)")
    for proto in ("tcp", "udp"):
        conv = [l for l in ts(a.pcap, "-q", "-z", f"conv,{proto}").splitlines() if "<->" in l]
        for l in conv[:5]:
            sizes = re.findall(r"(\d+) (bytes|kB|MB)", l)
            total = " ".join(sizes[2]) if len(sizes) >= 3 else "?"
            print(f"  {proto}: {' '.join(l.split()[:3])}  total {total}")
    print("[http requests]")
    http = ts(a.pcap, "-Y", "http.request", "-T", "fields", "-e", "ip.src", "-e", "http.request.method", "-e", "http.host",
              "-e", "http.request.uri", "-e", "http.user_agent").strip()
    print("  " + (http.replace("\n", "\n  ") if http else "none"))
    print("[dns queries]")
    names = ts(a.pcap, "-Y", "dns.flags.response == 0", "-T", "fields", "-e", "dns.qry.name").split()
    for n, c in Counter(names).most_common(8):
        print(f"  {c:4}x {n}")
    odd = [n for n in dict.fromkeys(names) if any(len(lbl) > 25 or re.fullmatch(r"[0-9a-f]{12,}", lbl) for lbl in n.split("."))
           or re.search(r"[0-9a-f]{12,}", n.split(".")[0])]
    if odd:
        print(f"  !! {len(odd)} names with long/hex labels (exfiltration?): " + ", ".join(odd[:4]) + (" ..." if len(odd) > 4 else ""))
    print("[credentials]")
    creds = ts(a.pcap, "-Y", "ftp.request.command == \"USER\" or ftp.request.command == \"PASS\" or http.authorization or "
               "pop.request or imap.request", "-T", "fields", "-e", "ftp.request.arg", "-e", "http.authorization",
               "-e", "pop.request.parameter", "-e", "imap.request").strip()
    print("  " + (creds.replace("\n", "\n  ") if creds else "none in cleartext protocols"))
    print("[flags in TCP streams]")
    found = 0
    for i in range(a.streams):
        out = ts(a.pcap, "-q", "-z", f"follow,tcp,ascii,{i}")
        if "Node 0" not in out:
            break
        for m in re.finditer(r"[A-Za-z0-9_]{2,10}\{[^}\s]{3,80}\}", out):
            print(f"  stream {i}: {m.group(0)}")
            found += 1
    print("  none (compressed/encoded payloads need exporting first)" if not found else "")
    if a.export:
        for proto in ("http", "smb", "tftp", "imf", "dicom"):
            ts(a.pcap, "--export-objects", f"{proto},{a.export}")
        print(f"[export] objects written to {a.export}/ (check them with `file *`)")


if __name__ == "__main__":
    main()

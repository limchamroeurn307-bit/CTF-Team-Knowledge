#!/usr/bin/env bash
# 05 HTTP in a PCAP from a Kali terminal: tshark statistics, request list, --export-objects, zcat.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/05/traffic.pcap; W=$(mktemp -d)
capinfos -c $P 2>/dev/null | tail -1 || true
tshark -r $P -q -z http,tree 2>/dev/null | grep -E 'Total|GET' | head -4
tshark -r $P -Y http.request -T fields -e ip.src -e http.host -e http.request.uri -e http.user_agent 2>/dev/null
tshark -r $P --export-objects http,$W/obj >/dev/null 2>&1
ls $W/obj; file $W/obj/*
zcat $W/obj/secret.txt.gz | head -2 | tee /tmp/f05
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/f05 | head -1)"

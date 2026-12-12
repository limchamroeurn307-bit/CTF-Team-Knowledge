#!/usr/bin/env bash
# 15 Source verification from a Kali terminal: exiftool compares dates/authors/software/sizes, ImageMagick's
# compare (PHASH metric) shows which candidate is the same picture. (Live: Google Lens, TinEye, Yandex; not run here.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
cd ../public/15
exiftool -s -ImageSize -Artist -ModifyDate -Software -Model viral.jpg candidates/*.jpg | grep -v '^$'
for c in candidates/*.jpg; do
  echo "[*] $c vs viral.jpg: PHASH $(compare -metric PHASH "$c" -resize 500x350! viral.jpg null: 2>&1 || true)"
done
orig=$(exiftool -s3 -T -ModifyDate -FileName candidates/*.jpg | sort | head -1 | cut -f2); echo "[*] earliest: $orig"
artist=$(exiftool -s3 -Artist candidates/$orig); echo "[*] photographer: $artist"
echo "[+] FLAG: FLAG{$(echo "$artist" | tr 'A-Z ' 'a-z_')}"

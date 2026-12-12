#!/usr/bin/env bash
# 01 Photo geolocation from a Kali terminal: exiftool -n gives decimal GPS; open the map link
# (offline lab: rank the gazetteer by distance with awk instead of a map).
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
P=../public/01
exiftool -GPSPosition -DateTimeOriginal -ModifyDate -Make $P/temple_trip.jpg
lat=$(exiftool -n -s3 -GPSLatitude $P/temple_trip.jpg); lon=$(exiftool -n -s3 -GPSLongitude $P/temple_trip.jpg)
echo "[*] decimal: $lat, $lon -> https://www.openstreetmap.org/?mlat=$lat&mlon=$lon#map=18/$lat/$lon"
awk -F, -v la="$lat" -v lo="$lon" 'NR>1 {
  p=3.14159265/180; dla=($2-la)*p; dlo=($3-lo)*p
  h=sin(dla/2)^2 + cos(la*p)*cos($2*p)*sin(dlo/2)^2
  printf "%8.0f m  %s\n", 12742000*atan2(sqrt(h), sqrt(1-h)), $1 }' $P/gazetteer.csv | sort -n | head -3 | tee /tmp/o01
place=$(head -1 /tmp/o01 | sed -E 's/^ *[0-9]+ m  //' | tr 'A-Z ' 'a-z_')
echo "[+] FLAG: FLAG{$place}"

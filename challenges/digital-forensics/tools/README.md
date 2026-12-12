# Digital forensics tools

Owner: P1. Type guides: [`../challenge-types/`](../challenge-types/). Tested team scripts: [`../scripts/`](../scripts/README.md).

> Evidence rule: work on copies, record `sha256sum` of the originals, never "fix" the only copy.

## First 10 minutes
| Min | Action |
|---|---|
| 0–2 | `sha256sum *`, `file *`, `python3 challenges/shared/scripts/file_triage.py <file>` (real type vs extension) |
| 2–4 | `python3 challenges/shared/scripts/flag_search.py <file> -r` (quick win check), `strings -n 8` |
| 4–7 | By type: image → `stego_check.py`; any file → `carve.py`; pcap → `pcap_summary.py`; db → `sqlite3 .tables`; logs → count by IP/user |
| 7–10 | Pick the type guide below; write down every finding with its offset/packet/row for the writeup |

## Evidence → type
| You have | Go to |
|---|---|
| File that won't open / `file` says *data* | [File signatures](../challenge-types/file-signatures/README.md) |
| Photo or document with "nothing" in it | [Metadata](../challenge-types/metadata-analysis/README.md) → [LSB stego](../challenge-types/lsb-steganography/README.md) |
| File bigger than it should be / second magic inside | [Embedded files](../challenge-types/embedded-files/README.md) |
| PCAP with HTTP | [PCAP HTTP analysis](../challenge-types/pcap-http-analysis/README.md) |
| PCAP with odd DNS names | [DNS exfiltration](../challenge-types/dns-exfiltration/README.md) |
| Password-protected archive | [Archive cracking](../challenge-types/archive-password-cracking/README.md) |
| `History`, `places.sqlite`, browser profile | [Browser artifacts](../challenge-types/browser-artifacts/README.md) |
| `auth.log`, syslog | [Log analysis](../challenge-types/log-analysis/README.md) |
| `access.log` (Apache/Nginx) | [Web server logs](../challenge-types/web-server-logs/README.md) |
| `.evtx` / wevtutil XML | [Windows event logs](../challenge-types/windows-event-logs/README.md) |
| `NTUSER.DAT`, `SYSTEM`, `.reg` export | [Windows registry](../challenge-types/windows-registry/README.md) |
| CloudTrail / cloud audit JSON | [Cloud logs](../challenge-types/cloud-logs/README.md) |
| `.eml` / `.msg` | [Email analysis](../challenge-types/email-analysis/README.md) |
| `.pdf` (two `%%EOF`, 'redacted') | [PDF forensics](../challenge-types/pdf-forensics/README.md) |
| `.docx` / `.xlsx` / `.docm` | [Office documents](../challenge-types/office-documents/README.md) |
| `.git` folder | [Git history](../challenge-types/git-history-forensics/README.md) |
| Memory dump (`.raw`, `.vmem`, `.mem`) | [Memory forensics](../challenge-types/memory-forensics/README.md) |
| Disk image (`.dd`, `.E01`, `.img`) | [Disk images and deleted files](../challenge-types/disk-image-deleted-files/README.md) → [Timeline analysis](../challenge-types/timeline-analysis/README.md) |
| Audio file | [Audio steganography](../challenge-types/audio-steganography/README.md) (DTMF/Morse/SSTV: misc audio guides) |

## Tool notes
| Tool | Use it for | Install / key command | Pitfalls |
|---|---|---|---|
| file, xxd, strings | Type, raw bytes, text | coreutils / `xxd` | `strings` misses compressed or UTF-16 text (`-e l`) |
| exiftool | All metadata | `apt install libimage-exiftool-perl`; `exiftool -a -G1 f` | Re-saving files strips metadata |
| binwalk / foremost | Signature scan and carving | `apt install binwalk foremost` | binwalk 2.x breaks with some capstone versions (use `carve.py` or foremost); false positives in compressed data |
| zsteg / StegSolve / stegseek | Image stego | `gem install zsteg`; stegseek release | zsteg: PNG/BMP only |
| Wireshark / tshark | Packet analysis, export objects | `apt install tshark` | `strings` on pcaps misses compressed/segmented data |
| NetworkMiner | Files/credentials from pcaps | GUI (Windows/mono) | Free edition limits some protocols |
| sqlite3 / DB Browser | Databases | `apt install sqlite3` | Copy DB + `-wal` before opening |
| Volatility 3 | Memory dumps | `pip install volatility3` | Needs symbol tables for Linux dumps |
| Sleuth Kit / Autopsy | Disk images, deleted files | `apt install sleuthkit` | Start with `mmls` to find partition offsets |
| john / hashcat / bkcrack | Archive and hash cracking | `apt install john hashcat` | Identify the hash mode first |
| CyberChef | Decoding found data | web | — |
| poppler-utils, qpdf | PDF text, attachments, decompression | `apt install poppler-utils qpdf` | `pdftotext` only shows the latest revision |
| oletools (olevba), openpyxl | Office macros, hidden sheets | `pip install oletools openpyxl` | Never enable macros in Office to 'see' them |
| sox / ffmpeg, tesseract | Spectrograms, OCR of what they show | `apt install sox ffmpeg tesseract-ocr` | Widen the frequency range: hidden text is often above 15 kHz |
| python-evtx, Chainsaw, Hayabusa | EVTX parsing and hunting | `pip install python-evtx` | Not used in the verified lab (the lab ships an XML export) |
| jq | Cloud JSON logs | `apt install jq` | Large trails: use `--stream` or Athena |

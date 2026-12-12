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
| `auth.log`, `access.log`, `.evtx` | [Log analysis](../challenge-types/log-analysis/README.md) |
| `.git` folder | [Git history](../challenge-types/git-history-forensics/README.md) |
| Memory dump (`.raw`, `.vmem`, `.mem`) | Memory forensics guide planned: start with `vol -f mem.raw windows.info`, `windows.pslist`, `windows.cmdline`, `windows.filescan` |
| Disk image (`.dd`, `.E01`, `.img`) | Disk forensics guide planned: `mmls`, `fls -r`, `icat` (Sleuth Kit) or Autopsy |
| Audio file | Spectrogram (Audacity/Sonic Visualiser), DTMF/morse, WAV LSB |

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

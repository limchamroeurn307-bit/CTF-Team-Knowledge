# Digital forensics scripts

Tested by `python3 challenges/shared/scripts/tests/run_tests.py` against the lab evidence (see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)). `stego_check.py` needs Pillow; `pcap_summary.py` needs tshark; `carve.py` is standard library only.

## Pick the right script
| Your task | Script | Command |
|---|---|---|
| What is this file really? | shared `file_triage.py` | `python3 challenges/shared/scripts/file_triage.py evidence.dat` |
| Is the flag just sitting somewhere (plain or encoded)? | shared `flag_search.py` | `python3 challenges/shared/scripts/flag_search.py evidence/ -r` |
| Image: hidden data? (type, appended data, metadata, LSB) | `stego_check.py` | `python3 stego_check.py photo.png` (`--save-planes out/` for bit-plane images) |
| Files hidden inside a file (binwalk -e replacement) | `carve.py` | `python3 carve.py blob.bin -x carved/` |
| Packet capture: what's in it, what to open next | `pcap_summary.py` | `python3 pcap_summary.py cap.pcap --export objects/` |
| Encoded strings found in evidence | shared `encoding_detector.py` | `python3 challenges/shared/scripts/encoding_detector.py 'NjQ2YzYx...'` |
| GPS coordinates from a photo | OSINT `exif_gps.py` | `python3 challenges/osint/scripts/exif_gps.py photo.jpg` |
| Hash found in evidence | shared `hash_identifier.py` | `python3 challenges/shared/scripts/hash_identifier.py <hash> -w wordlist` |

## Scripts
| Script | What it does | Limitations |
|---|---|---|
| [`stego_check.py`](stego_check.py) | Real type vs extension; data after the end marker; PNG text chunks, JPEG comments, EXIF; LSB text in R/G/B/A/RGB (both bit orders); flags found | No password stego (use steghide/stegseek); LSB only bit 0 |
| [`carve.py`](carve.py) | Signature scan with offsets for ~18 formats; extraction from each offset to the next hit | Cut-to-next-signature may leave trailing bytes; can't see inside compressed data |
| [`pcap_summary.py`](pcap_summary.py) | Protocol hierarchy, top conversations, HTTP requests, DNS names (flags hex/long labels), cleartext credentials, flags in TCP streams, object export | Needs tshark; encrypted traffic shows metadata only |

## Local lab
[`lab/`](lab/): `build.py` generates 21 evidence files (ZIP with wiped magic, EXIF photo, LSB PNG, JPEG+ZIP, HTTP and DNS PCAPs, encrypted ZIP + wordlist, Chrome History DB, auth.log, git repo, memory excerpt, ext2 disk images, registry export, Windows event XML, phishing email, WAV, PDF with revisions, XLSX, access.log, CloudTrail); reference solves verified in [lab/RESULTS.md](lab/RESULTS.md). Practice: [lab/EXERCISES.md](lab/EXERCISES.md).

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.

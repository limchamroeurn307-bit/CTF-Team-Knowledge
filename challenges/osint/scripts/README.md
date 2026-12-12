# OSINT scripts

Tested by `python3 challenges/shared/scripts/tests/run_tests.py` (see [TEST_RESULTS.md](../../shared/scripts/tests/TEST_RESULTS.md)). None of them sends requests to websites: they extract, generate and record; the browsing is yours.

## Pick the right script
| Your task | Script | Command |
|---|---|---|
| Where/when was this photo taken (metadata)? | `exif_gps.py` | `python3 exif_gps.py photo.jpg` (`--csv places.csv` ranks nearby places) |
| A name or handle: which usernames/profile URLs to check? | `username_variants.py` | `python3 username_variants.py "First Last" --extra 1999 --urls` |
| Keep a verifiable record of what you found | `evidence_logger.py` | `python3 evidence_logger.py add URL "note" --file shot.png --tag geo`; `md` for the writeup table |
| Who committed to this repository? | git | `git log --all --format='%h %an <%ae> %ad %s'` |
| Encoded text found on a page/record | shared `encoding_detector.py` | `python3 challenges/shared/scripts/encoding_detector.py 'ZmxhZ3s...'` |
| All metadata of a document | exiftool | `exiftool -a -G1 file.pdf` |

## Scripts
| Script | What it does | Limitations |
|---|---|---|
| [`exif_gps.py`](exif_gps.py) | Decimal GPS, altitude, bearing, capture time, camera; OSM/Google/Street View links; nearest places from a CSV | Only EXIF GPS (not XMP-only files); platforms strip EXIF |
| [`username_variants.py`](username_variants.py) | Handle variants from a name (separators, initials, suffixes) and profile URLs for ~17 platforms | Generates candidates only; use maigret/sherlock to check existence |
| [`evidence_logger.py`](evidence_logger.py) | CSV evidence log: UTC time, source, note, tags, SHA-256 of saved copies; list and Markdown export | Local file only; you still need to save screenshots/pages |

## Local lab
[`lab/`](lab/): offline material for the nine verifiable types (geotagged photo + gazetteer, git repository, account export, forum dump with a Gravatar hash, IP/ASN table, company documents and website, shadow measurements, image copies), verified in [lab/RESULTS.md](lab/RESULTS.md). Practice: [lab/EXERCISES.md](lab/EXERCISES.md). Types that need live services have illustrative examples in their guides.

**Kali terminal solutions:** each lab challenge also has `lab/solves/sNN_*.sh`, the same solve with standard Kali tools; `python3 lab/run_all.py --kali-only` runs just those. They appear in each type guide under *Kali terminal solution*.

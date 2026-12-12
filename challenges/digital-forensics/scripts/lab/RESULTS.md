# Digital Forensics Lab Verification Results

- Run: 2026-12-12 16:36 UTC
- Python 3.13.18 on Linux x86_64
- Result: **21/21 demos recovered their expected flag**

| # | Solve script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_file_signatures.py` | PASS | 0.1 | [results/s01.txt](results/s01.txt) |
| 02 | `solves/s02_metadata.py` | PASS | 0.1 | [results/s02.txt](results/s02.txt) |
| 03 | `solves/s03_lsb.py` | PASS | 0.1 | [results/s03.txt](results/s03.txt) |
| 04 | `solves/s04_embedded.py` | PASS | 0.0 | [results/s04.txt](results/s04.txt) |
| 05 | `solves/s05_pcap_http.py` | PASS | 0.5 | [results/s05.txt](results/s05.txt) |
| 06 | `solves/s06_dns_exfil.py` | PASS | 0.2 | [results/s06.txt](results/s06.txt) |
| 07 | `solves/s07_zip_password.py` | PASS | 0.0 | [results/s07.txt](results/s07.txt) |
| 08 | `solves/s08_sqlite_history.py` | PASS | 0.0 | [results/s08.txt](results/s08.txt) |
| 09 | `solves/s09_log_analysis.py` | PASS | 0.0 | [results/s09.txt](results/s09.txt) |
| 10 | `solves/s10_git_history.py` | PASS | 0.0 | [results/s10.txt](results/s10.txt) |
| 11 | `solves/s11_memory_strings.py` | PASS | 0.1 | [results/s11.txt](results/s11.txt) |
| 12 | `solves/s12_deleted_files.py` | PASS | 0.1 | [results/s12.txt](results/s12.txt) |
| 13 | `solves/s13_registry_userassist.py` | PASS | 0.0 | [results/s13.txt](results/s13.txt) |
| 14 | `solves/s14_windows_event_logs.py` | PASS | 0.1 | [results/s14.txt](results/s14.txt) |
| 15 | `solves/s15_email_headers.py` | PASS | 0.1 | [results/s15.txt](results/s15.txt) |
| 16 | `solves/s16_audio_steganography.py` | PASS | 0.8 | [results/s16.txt](results/s16.txt) |
| 17 | `solves/s17_pdf_forensics.py` | PASS | 0.1 | [results/s17.txt](results/s17.txt) |
| 18 | `solves/s18_office_documents.py` | PASS | 0.2 | [results/s18.txt](results/s18.txt) |
| 19 | `solves/s19_web_access_logs.py` | PASS | 0.0 | [results/s19.txt](results/s19.txt) |
| 20 | `solves/s20_cloud_logs.py` | PASS | 0.0 | [results/s20.txt](results/s20.txt) |
| 21 | `solves/s21_timeline.py` | PASS | 0.1 | [results/s21.txt](results/s21.txt) |

## Kali terminal solutions

- Result: **21/21 terminal solves recovered their expected flag**

| # | Script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_file_signatures.sh` | PASS | 0.0 | [results/s01_kali.txt](results/s01_kali.txt) |
| 02 | `solves/s02_metadata.sh` | PASS | 0.1 | [results/s02_kali.txt](results/s02_kali.txt) |
| 03 | `solves/s03_lsb.sh` | PASS | 0.1 | [results/s03_kali.txt](results/s03_kali.txt) |
| 04 | `solves/s04_embedded.sh` | PASS | 0.0 | [results/s04_kali.txt](results/s04_kali.txt) |
| 05 | `solves/s05_pcap_http.sh` | PASS | 0.4 | [results/s05_kali.txt](results/s05_kali.txt) |
| 06 | `solves/s06_dns_exfil.sh` | PASS | 0.2 | [results/s06_kali.txt](results/s06_kali.txt) |
| 07 | `solves/s07_zip_password.sh` | PASS | 0.0 | [results/s07_kali.txt](results/s07_kali.txt) |
| 08 | `solves/s08_sqlite_history.sh` | PASS | 0.0 | [results/s08_kali.txt](results/s08_kali.txt) |
| 09 | `solves/s09_log_analysis.sh` | PASS | 0.0 | [results/s09_kali.txt](results/s09_kali.txt) |
| 10 | `solves/s10_git_history.sh` | PASS | 0.0 | [results/s10_kali.txt](results/s10_kali.txt) |
| 11 | `solves/s11_memory_strings.sh` | PASS | 0.2 | [results/s11_kali.txt](results/s11_kali.txt) |
| 12 | `solves/s12_deleted_files.sh` | PASS | 0.1 | [results/s12_kali.txt](results/s12_kali.txt) |
| 13 | `solves/s13_registry_userassist.sh` | PASS | 0.0 | [results/s13_kali.txt](results/s13_kali.txt) |
| 14 | `solves/s14_windows_event_logs.sh` | PASS | 0.0 | [results/s14_kali.txt](results/s14_kali.txt) |
| 15 | `solves/s15_email_headers.sh` | PASS | 0.0 | [results/s15_kali.txt](results/s15_kali.txt) |
| 16 | `solves/s16_audio_steganography.sh` | PASS | 0.5 | [results/s16_kali.txt](results/s16_kali.txt) |
| 17 | `solves/s17_pdf_forensics.sh` | PASS | 0.0 | [results/s17_kali.txt](results/s17_kali.txt) |
| 18 | `solves/s18_office_documents.sh` | PASS | 0.0 | [results/s18_kali.txt](results/s18_kali.txt) |
| 19 | `solves/s19_web_access_logs.sh` | PASS | 0.0 | [results/s19_kali.txt](results/s19_kali.txt) |
| 20 | `solves/s20_cloud_logs.sh` | PASS | 0.0 | [results/s20_kali.txt](results/s20_kali.txt) |
| 21 | `solves/s21_timeline.sh` | PASS | 0.1 | [results/s21_kali.txt](results/s21_kali.txt) |

# PWN Lab Verification Results

- Run: 2026-12-12 06:11 UTC
- Python 3.13.18 on Linux x86_64
- Result: **8/8 demos recovered their expected flag**

| # | Solve script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_ret2win.py` | PASS | 0.4 | [results/s01.txt](results/s01.txt) |
| 02 | `solves/s02_variable_overwrite.py` | PASS | 0.3 | [results/s02.txt](results/s02.txt) |
| 03 | `solves/s03_shellcode.py` | PASS | 0.4 | [results/s03.txt](results/s03.txt) |
| 04 | `solves/s04_format_string.py` | PASS | 0.6 | [results/s04.txt](results/s04.txt) |
| 05 | `solves/s05_ret2libc.py` | PASS | 0.6 | [results/s05.txt](results/s05.txt) |
| 06 | `solves/s06_rop_chain.py` | PASS | 0.9 | [results/s06.txt](results/s06.txt) |
| 07 | `solves/s07_integer_overflow.py` | PASS | 0.3 | [results/s07.txt](results/s07.txt) |
| 08 | `solves/s08_canary_bypass.py` | PASS | 0.3 | [results/s08.txt](results/s08.txt) |

## Kali terminal solutions

- Result: **8/8 terminal solves recovered their expected flag**

| # | Script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_ret2win.sh` | PASS | 1.2 | [results/s01_kali.txt](results/s01_kali.txt) |
| 02 | `solves/s02_variable_overwrite.sh` | PASS | 0.0 | [results/s02_kali.txt](results/s02_kali.txt) |
| 03 | `solves/s03_shellcode.sh` | PASS | 0.9 | [results/s03_kali.txt](results/s03_kali.txt) |
| 04 | `solves/s04_format_string.sh` | PASS | 0.1 | [results/s04_kali.txt](results/s04_kali.txt) |
| 05 | `solves/s05_ret2libc.sh` | PASS | 3.0 | [results/s05_kali.txt](results/s05_kali.txt) |
| 06 | `solves/s06_rop_chain.sh` | PASS | 2.0 | [results/s06_kali.txt](results/s06_kali.txt) |
| 07 | `solves/s07_integer_overflow.sh` | PASS | 0.2 | [results/s07_kali.txt](results/s07_kali.txt) |
| 08 | `solves/s08_canary_bypass.sh` | PASS | 0.4 | [results/s08_kali.txt](results/s08_kali.txt) |

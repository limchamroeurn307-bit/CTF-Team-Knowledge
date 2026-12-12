# PWN Lab Verification Results

- Run: 2026-12-12 16:19 UTC
- Python 3.13.18 on Linux x86_64
- Result: **21/21 demos recovered their expected flag**

| # | Solve script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_ret2win.py` | PASS | 0.3 | [results/s01.txt](results/s01.txt) |
| 02 | `solves/s02_variable_overwrite.py` | PASS | 0.2 | [results/s02.txt](results/s02.txt) |
| 03 | `solves/s03_shellcode.py` | PASS | 0.3 | [results/s03.txt](results/s03.txt) |
| 04 | `solves/s04_format_string.py` | PASS | 0.5 | [results/s04.txt](results/s04.txt) |
| 05 | `solves/s05_ret2libc.py` | PASS | 0.6 | [results/s05.txt](results/s05.txt) |
| 06 | `solves/s06_rop_chain.py` | PASS | 0.4 | [results/s06.txt](results/s06.txt) |
| 07 | `solves/s07_integer_overflow.py` | PASS | 0.3 | [results/s07.txt](results/s07.txt) |
| 08 | `solves/s08_canary_bypass.py` | PASS | 0.3 | [results/s08.txt](results/s08.txt) |
| 09 | `solves/s09_use_after_free.py` | PASS | 0.3 | [results/s09.txt](results/s09.txt) |
| 10 | `solves/s10_double_free.py` | PASS | 0.2 | [results/s10.txt](results/s10.txt) |
| 11 | `solves/s11_tcache_poisoning.py` | PASS | 0.2 | [results/s11.txt](results/s11.txt) |
| 12 | `solves/s12_heap_overflow.py` | PASS | 0.2 | [results/s12.txt](results/s12.txt) |
| 13 | `solves/s13_pie_leak.py` | PASS | 0.2 | [results/s13.txt](results/s13.txt) |
| 14 | `solves/s14_partial_overwrite.py` | PASS | 0.3 | [results/s14.txt](results/s14.txt) |
| 15 | `solves/s15_got_overwrite.py` | PASS | 0.3 | [results/s15.txt](results/s15.txt) |
| 16 | `solves/s16_stack_pivot.py` | PASS | 0.2 | [results/s16.txt](results/s16.txt) |
| 17 | `solves/s17_off_by_one.py` | PASS | 0.3 | [results/s17.txt](results/s17.txt) |
| 18 | `solves/s18_seccomp_orw.py` | PASS | 0.5 | [results/s18.txt](results/s18.txt) |
| 19 | `solves/s19_srop.py` | PASS | 0.3 | [results/s19.txt](results/s19.txt) |
| 20 | `solves/s20_ret2dlresolve.py` | PASS | 0.3 | [results/s20.txt](results/s20.txt) |
| 21 | `solves/s21_toctou_race.py` | PASS | 0.4 | [results/s21.txt](results/s21.txt) |

## Kali terminal solutions

- Result: **21/21 terminal solves recovered their expected flag**

| # | Script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_ret2win.sh` | PASS | 1.2 | [results/s01_kali.txt](results/s01_kali.txt) |
| 02 | `solves/s02_variable_overwrite.sh` | PASS | 0.0 | [results/s02_kali.txt](results/s02_kali.txt) |
| 03 | `solves/s03_shellcode.sh` | PASS | 0.8 | [results/s03_kali.txt](results/s03_kali.txt) |
| 04 | `solves/s04_format_string.sh` | PASS | 0.1 | [results/s04_kali.txt](results/s04_kali.txt) |
| 05 | `solves/s05_ret2libc.sh` | PASS | 3.0 | [results/s05_kali.txt](results/s05_kali.txt) |
| 06 | `solves/s06_rop_chain.sh` | PASS | 1.9 | [results/s06_kali.txt](results/s06_kali.txt) |
| 07 | `solves/s07_integer_overflow.sh` | PASS | 0.1 | [results/s07_kali.txt](results/s07_kali.txt) |
| 08 | `solves/s08_canary_bypass.sh` | PASS | 0.5 | [results/s08_kali.txt](results/s08_kali.txt) |
| 09 | `solves/s09_use_after_free.sh` | PASS | 0.6 | [results/s09_kali.txt](results/s09_kali.txt) |
| 10 | `solves/s10_double_free.sh` | PASS | 1.2 | [results/s10_kali.txt](results/s10_kali.txt) |
| 11 | `solves/s11_tcache_poisoning.sh` | PASS | 0.0 | [results/s11_kali.txt](results/s11_kali.txt) |
| 12 | `solves/s12_heap_overflow.sh` | PASS | 0.0 | [results/s12_kali.txt](results/s12_kali.txt) |
| 13 | `solves/s13_pie_leak.sh` | PASS | 0.1 | [results/s13_kali.txt](results/s13_kali.txt) |
| 14 | `solves/s14_partial_overwrite.sh` | PASS | 0.0 | [results/s14_kali.txt](results/s14_kali.txt) |
| 15 | `solves/s15_got_overwrite.sh` | PASS | 0.2 | [results/s15_kali.txt](results/s15_kali.txt) |
| 16 | `solves/s16_stack_pivot.sh` | PASS | 0.5 | [results/s16_kali.txt](results/s16_kali.txt) |
| 17 | `solves/s17_off_by_one.sh` | PASS | 0.2 | [results/s17_kali.txt](results/s17_kali.txt) |
| 18 | `solves/s18_seccomp_orw.sh` | PASS | 0.8 | [results/s18_kali.txt](results/s18_kali.txt) |
| 19 | `solves/s19_srop.sh` | PASS | 0.7 | [results/s19_kali.txt](results/s19_kali.txt) |
| 20 | `solves/s20_ret2dlresolve.sh` | PASS | 0.6 | [results/s20_kali.txt](results/s20_kali.txt) |
| 21 | `solves/s21_toctou_race.sh` | PASS | 0.2 | [results/s21_kali.txt](results/s21_kali.txt) |

# Reverse Engineering Lab Verification Results

- Run: 2026-12-12 16:18 UTC
- Python 3.13.18 on Linux x86_64
- Result: **21/21 demos recovered their expected flag**

| # | Solve script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_password.py` | PASS | 0.0 | [results/s01.txt](results/s01.txt) |
| 02 | `solves/s02_xor_check.py` | PASS | 0.2 | [results/s02.txt](results/s02.txt) |
| 03 | `solves/s03_algorithm.py` | PASS | 0.2 | [results/s03.txt](results/s03.txt) |
| 04 | `solves/s04_constraints.py` | PASS | 0.2 | [results/s04.txt](results/s04.txt) |
| 05 | `solves/s05_bytecode.py` | PASS | 0.0 | [results/s05.txt](results/s05.txt) |
| 06 | `solves/s06_antidebug.py` | PASS | 0.5 | [results/s06.txt](results/s06.txt) |
| 07 | `solves/s07_packed.py` | PASS | 0.1 | [results/s07.txt](results/s07.txt) |
| 08 | `solves/s08_runtime.py` | PASS | 0.2 | [results/s08.txt](results/s08.txt) |
| 09 | `solves/s09_go_binary.py` | PASS | 0.3 | [results/s09.txt](results/s09.txt) |
| 10 | `solves/s10_rust_binary.py` | PASS | 0.3 | [results/s10.txt](results/s10.txt) |
| 11 | `solves/s11_java_bytecode.py` | PASS | 0.3 | [results/s11.txt](results/s11.txt) |
| 12 | `solves/s12_javascript_obfuscation.py` | PASS | 0.1 | [results/s12.txt](results/s12.txt) |
| 13 | `solves/s13_webassembly.py` | PASS | 0.1 | [results/s13.txt](results/s13.txt) |
| 14 | `solves/s14_custom_vm.py` | PASS | 0.1 | [results/s14.txt](results/s14.txt) |
| 15 | `solves/s15_symbolic_execution.py` | PASS | 2.5 | [results/s15.txt](results/s15.txt) |
| 16 | `solves/s16_anti_vm.py` | PASS | 0.1 | [results/s16.txt](results/s16.txt) |
| 17 | `solves/s17_self_modifying_code.py` | PASS | 0.4 | [results/s17.txt](results/s17.txt) |
| 18 | `solves/s18_network_protocol.py` | PASS | 0.0 | [results/s18.txt](results/s18.txt) |
| 19 | `solves/s19_firmware.py` | PASS | 0.0 | [results/s19.txt](results/s19.txt) |
| 20 | `solves/s20_game_save.py` | PASS | 0.0 | [results/s20.txt](results/s20.txt) |
| 21 | `solves/s21_malware_config.py` | PASS | 0.1 | [results/s21.txt](results/s21.txt) |

## Kali terminal solutions

- Result: **21/21 terminal solves recovered their expected flag**

| # | Script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_password.sh` | PASS | 0.3 | [results/s01_kali.txt](results/s01_kali.txt) |
| 02 | `solves/s02_xor_check.sh` | PASS | 0.2 | [results/s02_kali.txt](results/s02_kali.txt) |
| 03 | `solves/s03_algorithm.sh` | PASS | 0.1 | [results/s03_kali.txt](results/s03_kali.txt) |
| 04 | `solves/s04_constraints.sh` | PASS | 0.2 | [results/s04_kali.txt](results/s04_kali.txt) |
| 05 | `solves/s05_bytecode.sh` | PASS | 0.1 | [results/s05_kali.txt](results/s05_kali.txt) |
| 06 | `solves/s06_antidebug.sh` | PASS | 0.0 | [results/s06_kali.txt](results/s06_kali.txt) |
| 07 | `solves/s07_packed.sh` | PASS | 0.0 | [results/s07_kali.txt](results/s07_kali.txt) |
| 08 | `solves/s08_runtime.sh` | PASS | 0.2 | [results/s08_kali.txt](results/s08_kali.txt) |
| 09 | `solves/s09_go_binary.sh` | PASS | 0.1 | [results/s09_kali.txt](results/s09_kali.txt) |
| 10 | `solves/s10_rust_binary.sh` | PASS | 0.3 | [results/s10_kali.txt](results/s10_kali.txt) |
| 11 | `solves/s11_java_bytecode.sh` | PASS | 0.4 | [results/s11_kali.txt](results/s11_kali.txt) |
| 12 | `solves/s12_javascript_obfuscation.sh` | PASS | 0.1 | [results/s12_kali.txt](results/s12_kali.txt) |
| 13 | `solves/s13_webassembly.sh` | PASS | 0.1 | [results/s13_kali.txt](results/s13_kali.txt) |
| 14 | `solves/s14_custom_vm.sh` | PASS | 0.0 | [results/s14_kali.txt](results/s14_kali.txt) |
| 15 | `solves/s15_symbolic_execution.sh` | PASS | 2.0 | [results/s15_kali.txt](results/s15_kali.txt) |
| 16 | `solves/s16_anti_vm.sh` | PASS | 0.0 | [results/s16_kali.txt](results/s16_kali.txt) |
| 17 | `solves/s17_self_modifying_code.sh` | PASS | 0.2 | [results/s17_kali.txt](results/s17_kali.txt) |
| 18 | `solves/s18_network_protocol.sh` | PASS | 0.1 | [results/s18_kali.txt](results/s18_kali.txt) |
| 19 | `solves/s19_firmware.sh` | PASS | 0.0 | [results/s19_kali.txt](results/s19_kali.txt) |
| 20 | `solves/s20_game_save.sh` | PASS | 0.1 | [results/s20_kali.txt](results/s20_kali.txt) |
| 21 | `solves/s21_malware_config.sh` | PASS | 0.1 | [results/s21_kali.txt](results/s21_kali.txt) |

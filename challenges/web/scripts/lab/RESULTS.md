# Web Lab Verification Results

- Run: 2026-12-12 06:11 UTC
- Python 3.13.18 on Linux 6.18.44-fc-v1607
- Result: **42/42 demos recovered their expected flag**

| # | Solve script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_structure.py` | PASS | 0.2 | [results/s01.txt](results/s01.txt) |
| 02 | `solves/s02_dirs.py` | PASS | 0.2 | [results/s02.txt](results/s02.txt) |
| 03 | `solves/s03_source.py` | PASS | 0.1 | [results/s03.txt](results/s03.txt) |
| 04 | `solves/s04_js.py` | PASS | 0.1 | [results/s04.txt](results/s04.txt) |
| 05 | `solves/s05_api.py` | PASS | 0.2 | [results/s05.txt](results/s05.txt) |
| 06 | `solves/s06_http.py` | PASS | 0.1 | [results/s06.txt](results/s06.txt) |
| 07 | `solves/s07_cookie.py` | PASS | 0.1 | [results/s07.txt](results/s07.txt) |
| 08 | `solves/s08_sqli.py` | PASS | 0.1 | [results/s08.txt](results/s08.txt) |
| 09 | `solves/s09_blind.py` | PASS | 0.5 | [results/s09.txt](results/s09.txt) |
| 10 | `solves/s10_xss_context.py` | PASS | 3.2 | [results/s10.txt](results/s10.txt) |
| 11 | `solves/s11_stored_xss.py` | PASS | 3.3 | [results/s11.txt](results/s11.txt) |
| 12 | `solves/s12_reflected_xss.py` | PASS | 3.3 | [results/s12.txt](results/s12.txt) |
| 13 | `solves/s13_dom_xss.py` | PASS | 3.3 | [results/s13.txt](results/s13.txt) |
| 14 | `solves/s14_csrf.py` | PASS | 3.3 | [results/s14.txt](results/s14.txt) |
| 15 | `solves/s15_ssrf.py` | PASS | 0.2 | [results/s15.txt](results/s15.txt) |
| 16 | `solves/s16_lfi.py` | PASS | 0.2 | [results/s16.txt](results/s16.txt) |
| 17 | `solves/s17_rfi.py` | PASS | 0.2 | [results/s17.txt](results/s17.txt) |
| 18 | `solves/s18_traversal.py` | PASS | 0.2 | [results/s18.txt](results/s18.txt) |
| 19 | `solves/s19_upload.py` | PASS | 0.1 | [results/s19.txt](results/s19.txt) |
| 20 | `solves/s20_cmdi.py` | PASS | 0.2 | [results/s20.txt](results/s20.txt) |
| 21 | `solves/s21_ssti.py` | PASS | 0.2 | [results/s21.txt](results/s21.txt) |
| 22 | `solves/s22_xxe.py` | PASS | 0.1 | [results/s22.txt](results/s22.txt) |
| 23 | `solves/s23_pickle.py` | PASS | 0.1 | [results/s23.txt](results/s23.txt) |
| 24 | `solves/s24_authbypass.py` | PASS | 0.2 | [results/s24.txt](results/s24.txt) |
| 25 | `solves/s25_bac.py` | PASS | 0.2 | [results/s25.txt](results/s25.txt) |
| 26 | `solves/s26_idor.py` | PASS | 0.2 | [results/s26.txt](results/s26.txt) |
| 27 | `solves/s27_jwt.py` | PASS | 0.2 | [results/s27.txt](results/s27.txt) |
| 28 | `solves/s28_fixation.py` | PASS | 0.1 | [results/s28.txt](results/s28.txt) |
| 29 | `solves/s29_reset.py` | PASS | 0.2 | [results/s29.txt](results/s29.txt) |
| 30 | `solves/s30_race.py` | PASS | 0.6 | [results/s30.txt](results/s30.txt) |
| 31 | `solves/s31_proto.py` | PASS | 0.2 | [results/s31.txt](results/s31.txt) |
| 32 | `solves/s32_smuggling.py` | PASS | 0.4 | [results/s32.txt](results/s32.txt) |
| 33 | `solves/s33_cache.py` | PASS | 13.4 | [results/s33.txt](results/s33.txt) |
| 34 | `solves/s34_cors.py` | PASS | 3.3 | [results/s34.txt](results/s34.txt) |
| 35 | `solves/s35_graphql.py` | PASS | 0.2 | [results/s35.txt](results/s35.txt) |
| 36 | `solves/s36_websocket.py` | PASS | 0.2 | [results/s36.txt](results/s36.txt) |
| 37 | `solves/s37_oauth.py` | PASS | 3.3 | [results/s37.txt](results/s37.txt) |
| 38 | `solves/s38_massassign.py` | PASS | 0.1 | [results/s38.txt](results/s38.txt) |
| 39 | `solves/s39_logic.py` | PASS | 0.1 | [results/s39.txt](results/s39.txt) |
| 40 | `solves/s40_review.py` | PASS | 0.2 | [results/s40.txt](results/s40.txt) |
| 41 | `solves/s41_git.py` | PASS | 0.2 | [results/s41.txt](results/s41.txt) |
| 42 | `solves/s42_cbc.py` | PASS | 0.1 | [results/s42.txt](results/s42.txt) |

## Kali terminal solutions

- Result: **42/42 terminal solves recovered their expected flag**

| # | Script | Result | Seconds | Output |
|---|---|---|---|---|
| 01 | `solves/s01_structure.sh` | PASS | 0.1 | [results/s01_kali.txt](results/s01_kali.txt) |
| 02 | `solves/s02_dirs.sh` | PASS | 4.7 | [results/s02_kali.txt](results/s02_kali.txt) |
| 03 | `solves/s03_source.sh` | PASS | 0.0 | [results/s03_kali.txt](results/s03_kali.txt) |
| 04 | `solves/s04_js.sh` | PASS | 0.0 | [results/s04_kali.txt](results/s04_kali.txt) |
| 05 | `solves/s05_api.sh` | PASS | 0.0 | [results/s05_kali.txt](results/s05_kali.txt) |
| 06 | `solves/s06_http.sh` | PASS | 0.0 | [results/s06_kali.txt](results/s06_kali.txt) |
| 07 | `solves/s07_cookie.sh` | PASS | 0.0 | [results/s07_kali.txt](results/s07_kali.txt) |
| 08 | `solves/s08_sqli.sh` | PASS | 1.2 | [results/s08_kali.txt](results/s08_kali.txt) |
| 09 | `solves/s09_blind.sh` | PASS | 2.3 | [results/s09_kali.txt](results/s09_kali.txt) |
| 10 | `solves/s10_xss_context.sh` | PASS | 4.2 | [results/s10_kali.txt](results/s10_kali.txt) |
| 11 | `solves/s11_stored_xss.sh` | PASS | 4.2 | [results/s11_kali.txt](results/s11_kali.txt) |
| 12 | `solves/s12_reflected_xss.sh` | PASS | 4.1 | [results/s12_kali.txt](results/s12_kali.txt) |
| 13 | `solves/s13_dom_xss.sh` | PASS | 4.1 | [results/s13_kali.txt](results/s13_kali.txt) |
| 14 | `solves/s14_csrf.sh` | PASS | 3.3 | [results/s14_kali.txt](results/s14_kali.txt) |
| 15 | `solves/s15_ssrf.sh` | PASS | 0.1 | [results/s15_kali.txt](results/s15_kali.txt) |
| 16 | `solves/s16_lfi.sh` | PASS | 0.0 | [results/s16_kali.txt](results/s16_kali.txt) |
| 17 | `solves/s17_rfi.sh` | PASS | 0.1 | [results/s17_kali.txt](results/s17_kali.txt) |
| 18 | `solves/s18_traversal.sh` | PASS | 0.0 | [results/s18_kali.txt](results/s18_kali.txt) |
| 19 | `solves/s19_upload.sh` | PASS | 0.0 | [results/s19_kali.txt](results/s19_kali.txt) |
| 20 | `solves/s20_cmdi.sh` | PASS | 0.0 | [results/s20_kali.txt](results/s20_kali.txt) |
| 21 | `solves/s21_ssti.sh` | PASS | 0.0 | [results/s21_kali.txt](results/s21_kali.txt) |
| 22 | `solves/s22_xxe.sh` | PASS | 0.0 | [results/s22_kali.txt](results/s22_kali.txt) |
| 23 | `solves/s23_pickle.sh` | PASS | 0.1 | [results/s23_kali.txt](results/s23_kali.txt) |
| 24 | `solves/s24_authbypass.sh` | PASS | 0.1 | [results/s24_kali.txt](results/s24_kali.txt) |
| 25 | `solves/s25_bac.sh` | PASS | 0.1 | [results/s25_kali.txt](results/s25_kali.txt) |
| 26 | `solves/s26_idor.sh` | PASS | 0.1 | [results/s26_kali.txt](results/s26_kali.txt) |
| 27 | `solves/s27_jwt.sh` | PASS | 2.2 | [results/s27_kali.txt](results/s27_kali.txt) |
| 28 | `solves/s28_fixation.sh` | PASS | 0.0 | [results/s28_kali.txt](results/s28_kali.txt) |
| 29 | `solves/s29_reset.sh` | PASS | 0.0 | [results/s29_kali.txt](results/s29_kali.txt) |
| 30 | `solves/s30_race.sh` | PASS | 0.5 | [results/s30_kali.txt](results/s30_kali.txt) |
| 31 | `solves/s31_proto.sh` | PASS | 0.0 | [results/s31_kali.txt](results/s31_kali.txt) |
| 32 | `solves/s32_smuggling.sh` | PASS | 6.5 | [results/s32_kali.txt](results/s32_kali.txt) |
| 33 | `solves/s33_cache.sh` | PASS | 14.7 | [results/s33_kali.txt](results/s33_kali.txt) |
| 34 | `solves/s34_cors.sh` | PASS | 4.2 | [results/s34_kali.txt](results/s34_kali.txt) |
| 35 | `solves/s35_graphql.sh` | PASS | 0.1 | [results/s35_kali.txt](results/s35_kali.txt) |
| 36 | `solves/s36_websocket.sh` | PASS | 2.0 | [results/s36_kali.txt](results/s36_kali.txt) |
| 37 | `solves/s37_oauth.sh` | PASS | 4.1 | [results/s37_kali.txt](results/s37_kali.txt) |
| 38 | `solves/s38_massassign.sh` | PASS | 0.0 | [results/s38_kali.txt](results/s38_kali.txt) |
| 39 | `solves/s39_logic.sh` | PASS | 0.0 | [results/s39_kali.txt](results/s39_kali.txt) |
| 40 | `solves/s40_review.sh` | PASS | 0.0 | [results/s40_kali.txt](results/s40_kali.txt) |
| 41 | `solves/s41_git.sh` | PASS | 0.1 | [results/s41_kali.txt](results/s41_kali.txt) |
| 42 | `solves/s42_cbc.sh` | PASS | 0.0 | [results/s42_kali.txt](results/s42_kali.txt) |

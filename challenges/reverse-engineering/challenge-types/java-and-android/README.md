# Java bytecode and Android apps

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s11_java_bytecode.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Python bytecode (.pyc) reversing](../python-bytecode/README.md) · [JavaScript obfuscation](../javascript-obfuscation/README.md)
> **Practice first:** exercise R11 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Java compiles to JVM bytecode in `.class` files (in `.jar`); Android compiles to DEX in `.apk`. Both decompile to near-source code.
- **Objective:** Decompile or disassemble the class, read the check, invert it.
- **Concepts:** JVM stack machine, constant pool, static initialisers (`<clinit>`), DEX/smali.
- **Typical difficulty:** Beginner → Intermediate (obfuscators like ProGuard rename symbols).

## Recognition

- `.jar`/`.class` (magic `CAFEBABE`), `.apk` (ZIP with `classes.dex`, `AndroidManifest.xml`).
- `file`: Java archive data / Zip archive.

## Prerequisites

- javap opcodes: `bipush`/`sipush` push constants, `iastore` stores into arrays, `ixor`, `imul`, `iadd`.
- APK: `jadx` gives Java source; `apktool` gives smali + resources.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| javap (JDK) | Disassemble a class | `javap -c -p -constants Checker` |
| jadx / jadx-gui | Decompile APK/DEX/JAR to Java (not run here) | `jadx -d out app.apk` |
| CFR / JD-GUI / Recaf | Decompile and edit JARs | `java -jar cfr.jar app.jar` |
| apktool | Smali + resources of an APK | `apktool d app.apk` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. Unzip and list classes (or open in jadx).
2. Find the check method and any static data (`static {}`).
3. Rewrite the check in Python and invert it.
4. Android: also check `res/values/strings.xml`, native libs (`lib/*/`) and the manifest.

**If that fails:**
- Heavy obfuscation → run it (`java -cp`) with a debugger or hook with Frida (Android).
- Native code via JNI → reverse the `.so` like any ELF.

## Worked example (verified in the local lab)

`checker.jar` with `Checker.check()` computing `((c * 3 + i) ^ 0x55)` per character against an int array built in `<clinit>`.

Challenge files (`public/11/`): `checker.jar`

<!-- BEGIN demo-code s11 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s11_java_bytecode.py`_

```python
"""11 Java bytecode: unzip the jar and read Checker.class with javap. The array DATA is built in <clinit>;
check() computes ((c * 3 + i) ^ 0x55) per character. Invert it."""
import re
import tempfile
from common import pub, sh, step, show, done, find_flag

jar = pub("11", "checker.jar")
d = tempfile.mkdtemp()
show("jar contents", sh(f"cd {d} && unzip -o -q {jar} && find . -type f | sort").split())
step("javap -c -p: the check() loop")
dis = sh(f"javap -c -p -constants -cp {d} Checker 2>/dev/null")
chk = dis.split("static boolean check")[1].split("public static void main")[0]
print("    " + "\n    ".join(l.strip() for l in chk.splitlines() if re.search(r"(iconst_3|imul|iadd|bipush|ixor|iaload|charAt)", l)))
step("static {} fills DATA: each element = (index push, value push, iastore)")
clinit = dis.split("static {};")[1]
pushes = re.findall(r"(?:iconst_(\d)|bipush\s+(-?\d+)|sipush\s+(-?\d+))", clinit)
vals = [int(a or b or c) for a, b, c in pushes]
n = vals[0]                                            # first push = array length (newarray)
data = [vals[1 + 2 * i + 1] for i in range(n)]       # then (index, value) pairs
show("DATA", data[:8] + ["..."])
flag = "".join(chr(((v ^ 0x55) - i) // 3) for i, v in enumerate(data))
show("check", sh(f"java -jar {jar} '{flag}' 2>/dev/null").strip())
done(find_flag(flag))
```
<!-- END demo-code s11 -->

Output of the verified run:

<!-- BEGIN demo-output s11 -->
```text
$ python3 solves/s11_java_bytecode.py
jar contents: ['./Checker.class', './META-INF/MANIFEST.MF']
[*] javap -c -p: the check() loop
    25: invokevirtual #19                 // Method java/lang/String.charAt:(I)C
    28: iconst_3
    29: imul
    31: iadd
    32: bipush        85
    34: ixor
    39: iaload
[*] static {} fills DATA: each element = (index push, value push, iastore)
    DATA: [135, 176, 144, 141, 288, 278, 380, 316, '...']
    check: Correct!
[+] FLAG: FLAG{javap_reads_the_bytecode}
```
<!-- END demo-output s11 -->

**Why it works:** javap shows the arithmetic in check() and the array constants in the static initializer; the inverse is `((v ^ 0x55) - i) / 3`.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s11 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s11_java_bytecode.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 11 Java bytecode from a Kali terminal: unzip the jar, javap -c shows check() and the static initializer.
# (jadx-gui / jd-gui / CFR give Java source, javap ships with every JDK.)
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=11; rm -rf /tmp/j$N; mkdir -p /tmp/j$N; cd /tmp/j$N
unzip -q -o "$OLDPWD/../public/$N/checker.jar"; ls
javap -c -p -constants Checker 2>/dev/null > checker.txt
awk '/static boolean check/,/ireturn/' checker.txt | grep -E 'iconst_3|imul|iadd|bipush|ixor' | head -6
# static {} : newarray, then (dup, index, value, iastore) per element -> take every value push before an iastore
awk '/static \{\};/,0' checker.txt | grep -B1 iastore | grep -oP '(bipush|sipush|iconst_)\s*\K-?\d+' > data.txt
echo "[*] $(wc -l < data.txt) array values"
awk '{ printf "%c", int(((xor($1, 85)) - (NR - 1)) / 3) } END { print "" }' data.txt | tee /tmp/r$N
java -jar "$OLDPWD/../public/$N/checker.jar" "$(cat /tmp/r$N)" 2>/dev/null
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s11 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s11 -->
```text
$ bash solves/s11_java_bytecode.sh
Checker.class
META-INF
[*] 30 array values
FLAG{javap_reads_the_bytecode}
Correct!
[+] FLAG: FLAG{javap_reads_the_bytecode}
```
<!-- END demo-kali-output s11 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading only the decompiled view when the decompiler mis-renders arithmetic: confirm with javap.
- Forgetting Java chars are UTF-16.

### Advanced techniques and variations

- Android dynamic analysis: emulator + Frida hooks on the check method.
- Kotlin: same bytecode, extra metadata; jadx handles it.

## Quick reference

| Clue / situation | First action |
|---|---|
| `.jar` / `.class` | javap -c or a decompiler |
| `.apk` | jadx-gui, then apktool for resources |

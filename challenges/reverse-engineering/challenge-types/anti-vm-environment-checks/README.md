# Anti-VM and environment checks

> **Category:** Reverse Engineering · Dynamic analysis · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Lab demo:** `solves/s16_anti_vm.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Anti-debugging](../anti-debugging/README.md) · [Malware-style config extraction](../malware-config-extraction/README.md)
> **Practice first:** exercise R16 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Samples refuse to run (or behave differently) in VMs, sandboxes or debuggers by checking CPU flags, hardware names, files, processes or timing.
- **Objective:** Find the checks and bypass them by patching, hooking or faking the environment.
- **Concepts:** CPUID hypervisor bit, DMI strings, artefact files, patching with NOPs/returns.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- Strings: `/proc/cpuinfo`, `hypervisor`, `VBox`, `VMware`, `QEMU`, `/sys/class/dmi/id/*`, `docker`.
- Program exits immediately with a vague message in your VM.

## Prerequisites

- File offset vs virtual address (`readelf -S`: offset = addr − section addr + section offset).
- x86 patch bytes: `31 c0 c3` = `xor eax, eax; ret`, `90` = nop, `eb` = short jmp.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| strings | Quick look at embedded text | `strings -n 6 ./crackme` |
| readelf + dd | Patch bytes in a copy | `printf '\x31\xc0\xc3' \| dd of=copy bs=1 seek=OFF conv=notrunc` |
| Ghidra / IDA Free / Binary Ninja | Decompile to C-like code; rename variables as you understand them | Ghidra: *File → Import*, then *Window → Decompile* |
| LD_PRELOAD / Frida | Hook fopen/strstr instead of patching | `LD_PRELOAD=./fake.so ./sample` |

### Scripts and automation

- `challenges/reverse-engineering/scripts/re_triage.py <file>` (format, stripped, packer, interesting imports/strings, which guide)

## Solving workflow

1. List the environment strings and find the function that uses them.
2. Decide: patch the decision function, patch the branch, or fake the environment.
3. Patch a copy and run it in your VM.

**If that fails:**
- Timing checks (rdtsc) → patch the comparison or set a gdb breakpoint after it.
- Many checks in many places → hook libc functions (`fopen`, `strstr`) with LD_PRELOAD.

## Worked example (verified in the local lab)

A sample whose `is_vm()` reads CPU and DMI information (and in this lab always reports a sandbox).

Challenge files (`public/16/`): `sample`

<!-- BEGIN demo-code s16 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s16_anti_vm.py`_

```python
"""16 Anti-VM: strings show what the sample checks; is_vm() decides. Patch is_vm to `xor eax, eax; ret`
in a copy of the file and run the copy."""
import shutil
import stat
from elftools.elf.elffile import ELFFile
from common import pub, sh, run, step, show, done, find_flag

b = pub("16", "sample")
show("environment strings", sh(f"strings {b} | grep -E 'proc|sys/|hypervisor|QEMU|VirtualBox|docker'").split())
show("run as is", run(b, "").strip())
with open(b, "rb") as f:
    elf = ELFFile(f)
    va = elf.get_section_by_name(".symtab").get_symbol_by_name("is_vm")[0]["st_value"]
    seg = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] <= va < s["p_vaddr"] + s["p_filesz"])
    off = va - seg["p_vaddr"] + seg["p_offset"]
show("is_vm", f"address {hex(va)} -> file offset {hex(off)}")
patched = b.with_name("sample.patched")
shutil.copy(b, patched)
data = bytearray(patched.read_bytes()); data[off:off + 3] = b"\x31\xc0\xc3"; patched.write_bytes(data)
patched.chmod(patched.stat().st_mode | stat.S_IEXEC)
step("Patched is_vm: 31 c0 c3 = xor eax, eax ; ret (always 'not a VM')")
out = run(patched, "")
show("run patched copy", out.strip())
done(find_flag(out))
```
<!-- END demo-code s16 -->

Output of the verified run:

<!-- BEGIN demo-output s16 -->
```text
$ python3 solves/s16_anti_vm.py
environment strings: ['hypervisor', '/proc/cpuinfo', 'VirtualBox', '/sys/class/dmi/id/product_name', 'QEMU', '/sys/class/dmi/id/sys_vendor', 'docker', '/proc/1/cgroup']
    run as is: Analysis environment detected. Exiting.
    is_vm: address 0x12f7 -> file offset 0x12f7
[*] Patched is_vm: 31 c0 c3 = xor eax, eax ; ret (always 'not a VM')
    run patched copy: FLAG{patch_the_vm_check_out}
[+] FLAG: FLAG{patch_the_vm_check_out}
```
<!-- END demo-output s16 -->

**Why it works:** replacing the start of is_vm with `xor eax, eax; ret` makes it always return 0, so the decoding path runs.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s16 -->
_File: `challenges/reverse-engineering/scripts/lab/solves/s16_anti_vm.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 16 Anti-VM from a Kali terminal: strings shows the checks, nm + readelf turn is_vm's address into a file
# offset, printf | dd patches 'xor eax,eax; ret' into a copy.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=16; cd ../public/$N
strings sample | grep -E 'proc|sys/|hypervisor|QEMU|VirtualBox|docker'
./sample || true
va=$(nm sample | awk '$3=="is_vm"{print $1}')
read -r sec_addr sec_off < <(readelf -SW sample | awk '$2==".text"{print $4, $5}')
off=$(( 0x$va - 0x$sec_addr + 0x$sec_off )); echo "[*] is_vm at 0x$va -> file offset $off"
cp sample /tmp/sample.patched
printf '\x31\xc0\xc3' | dd of=/tmp/sample.patched bs=1 seek=$off conv=notrunc status=none
objdump -d -M intel --start-address=0x$va --stop-address=$(( 0x$va + 3 )) /tmp/sample.patched | tail -2
/tmp/sample.patched | tee /tmp/r$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/r$N | head -1)"
```
<!-- END demo-kali s16 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s16 -->
```text
$ bash solves/s16_anti_vm.sh
hypervisor
/proc/cpuinfo
VirtualBox
/sys/class/dmi/id/product_name
QEMU
/sys/class/dmi/id/sys_vendor
docker
/proc/1/cgroup
Analysis environment detected. Exiting.
[*] is_vm at 0x00000000000012f7 -> file offset 4855
    12f7:	31 c0                	xor    eax,eax
    12f9:	c3                   	ret
FLAG{patch_the_vm_check_out}
[+] FLAG: FLAG{patch_the_vm_check_out}
```
<!-- END demo-kali-output s16 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Patching the original file (keep it for comparison).
- Using the virtual address as file offset in PIE/non-PIE binaries without checking.

### Advanced techniques and variations

- Hardware breakpoints and stealth debuggers (ScyllaHide on Windows).
- Windows samples: registry keys, MAC address prefixes, process names.

## Quick reference

| Clue / situation | First action |
|---|---|
| `hypervisor` / `VBox` strings | Find the check function and patch it |

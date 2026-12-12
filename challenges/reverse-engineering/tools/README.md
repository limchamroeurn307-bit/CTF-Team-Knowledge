# Reverse engineering tools

Owner: P1. Type guides: [`../challenge-types/`](../challenge-types/). Tested team scripts: [`../scripts/`](../scripts/README.md).

> Unknown binaries run only in a VM or container. Static analysis (reading) is always safe; running is not.

## First 15 minutes
| Min | Action |
|---|---|
| 0–2 | `file`, `python3 challenges/reverse-engineering/scripts/re_triage.py <file>`: format, stripped?, packed?, interesting imports/strings |
| 2–4 | Packed → unpack first. .pyc/.NET/Java/APK → use the language-specific decompiler, not Ghidra |
| 4–10 | Ghidra/IDA: find `main` (or the string `Correct`/`Wrong` → xref) and the check function; rename variables |
| 10–13 | Decide: invert it (static), solve it (z3), or read the answer at runtime (gdb/ltrace) |
| 13–15 | Script the solution; verify by running the binary with your answer (in the VM) |

## Situation → type
| You observe | Go to |
|---|---|
| Password visible in `strings`, `strcmp` import | [Static string analysis](../challenge-types/static-string-analysis/README.md) |
| `in[i] ^ key[...] == expected[i]` | [XOR-encoded check](../challenge-types/xor-encoded-check/README.md) |
| Loop of + ^ rotate, then memcmp with a constant | [Algorithm reversing](../challenge-types/algorithm-reversing/README.md) |
| Dozens of equations on input characters | [Constraint solving (z3)](../challenge-types/constraint-solving-z3/README.md) |
| `.pyc`, PyInstaller exe | [Python bytecode](../challenge-types/python-bytecode/README.md) |
| Different behaviour under gdb, `ptrace` import | [Anti-debugging](../challenge-types/anti-debugging/README.md) |
| High entropy, `UPX!`, no strings | [Packed binaries](../challenge-types/packed-binaries/README.md) |
| Expected value built at runtime / stripped | [Dynamic analysis with gdb](../challenge-types/dynamic-analysis-gdb/README.md) |
| Java/Android (`.jar`, `.apk`), .NET, Go, Rust, WASM | Language-specific guides planned; tools below |

## Tool notes
| Tool | Use it for | Install / key command | Pitfalls |
|---|---|---|---|
| Ghidra | Free decompiler for most native formats | ghidra-sre.org (needs Java 21) | Re-type variables (char vs int) to get correct arithmetic |
| IDA Free / Binary Ninja Free | Alternative decompilers | vendor sites | Free editions limit architectures/features |
| gdb + pwndbg/GEF | Breakpoints, memory, registers | `gdb ./bin` | PIE base 0x555555554000 under gdb; `break func` may stop in the loader |
| ltrace / strace | Library calls / syscalls with arguments | `ltrace ./bin <<< AAAA` | Not for static binaries (ltrace) |
| objdump / readelf / nm | Quick disassembly, sections, symbols | binutils | Use `-M intel` for Intel syntax |
| z3-solver / angr | Constraint solving / symbolic execution | `pip install z3-solver angr` | angr is heavy; start with z3 on copied conditions |
| upx, Detect It Easy | Unpacking / packer identification | `upx -d -o out in`, `diec file` | Work on copies |
| pycdc / decompyle3 / pyinstxtractor | Python bytecode | GitHub releases / `pip install decompyle3` | Match the Python version |
| jadx / JADX-GUI | Android/Java decompilation | GitHub releases | Obfuscated names: rename as you go |
| dnSpy / ILSpy | .NET decompilation and debugging | GitHub releases | Run in a Windows VM |
| Frida | Runtime hooking on Linux/Android/Windows | `pip install frida-tools` | Version must match the frida-server on devices |
| wabt (wasm2wat, wasm-decompile) | WebAssembly | `apt install wabt` | Browser devtools can debug wasm too |

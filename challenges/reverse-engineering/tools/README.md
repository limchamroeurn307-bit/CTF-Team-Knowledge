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
| `Go BuildID`, `runtime.*` symbols, huge static binary | [Go binaries](../challenge-types/go-binaries/README.md) |
| `_ZN…`/`_R…` symbols, Rust panic strings | [Rust binaries](../challenge-types/rust-binaries/README.md) |
| `.jar`, `.class` (CAFEBABE), `.apk` | [Java and Android](../challenge-types/java-and-android/README.md) |
| `Mono/.Net assembly`, `mscoree.dll` | [.NET reversing](../challenge-types/dotnet-reversing/README.md) (illustrative) |
| `_0x…` names, `eval(` of decoded strings | [JavaScript obfuscation](../challenge-types/javascript-obfuscation/README.md) |
| `\0asm` magic, `.wasm` | [WebAssembly](../challenge-types/webassembly/README.md) |
| `switch(op)` inside a loop over a byte array | [Custom VMs](../challenge-types/custom-vm-bytecode/README.md) |
| Many branchy per-character checks | [angr](../challenge-types/symbolic-execution-angr/README.md) |
| Exits early in a VM; `hypervisor`/`VBox` strings | [Anti-VM checks](../challenge-types/anti-vm-environment-checks/README.md) |
| `mprotect` + XOR loop over code; garbage disassembly | [Self-modifying code](../challenge-types/self-modifying-code/README.md) |
| Client/server with `socket`, magic bytes in packets | [Protocol reversing](../challenge-types/network-protocol-reversing/README.md) |
| Router `.bin` with a vendor header, `hsqs`/`1f8b08` inside | [Firmware analysis](../challenge-types/firmware-analysis/README.md) |
| Save file + 'checksum mismatch' | [Save files](../challenge-types/game-save-files/README.md) |
| High-entropy blob + RC4/XOR loop, C2-like strings | [Config extraction](../challenge-types/malware-config-extraction/README.md) |

## Tool notes
| Tool | Use it for | Install / key command | Pitfalls |
|---|---|---|---|
| Ghidra | Free decompiler for most native formats | ghidra-sre.org (needs Java 21) | Re-type variables (char vs int) to get correct arithmetic |
| IDA Free / Binary Ninja Free | Alternative decompilers | vendor sites | Free editions limit architectures/features |
| gdb + pwndbg/GEF | Breakpoints, memory, registers | `gdb ./bin` | PIE base 0x555555554000 under gdb; `break func` may stop in the loader |
| ltrace / strace | Library calls / syscalls with arguments | `ltrace ./bin <<< AAAA` | Not for static binaries (ltrace) |
| objdump / readelf / nm | Quick disassembly, sections, symbols | binutils | Use `-M intel` for Intel syntax |
| z3-solver / angr | Constraint solving / symbolic execution | `pip install z3-solver angr` | angr is heavy (and pins its own capstone/z3 versions: use a venv); start with z3 on copied conditions |
| javap / node / go / rustc | Built-in tools of each language: disassemble classes, run JS/WASM, build test programs | JDK, `apt install nodejs golang rustc` | `node` runs untrusted JS with full file access: VM only |
| GoReSym, rustfilt, FLOSS, capa | Go symbol recovery, Rust demangling, obfuscated strings, capabilities | GitHub releases | Not used in the verified lab runs |
| upx, Detect It Easy | Unpacking / packer identification | `upx -d -o out in`, `diec file` | Work on copies |
| pycdc / decompyle3 / pyinstxtractor | Python bytecode | GitHub releases / `pip install decompyle3` | Match the Python version |
| jadx / JADX-GUI | Android/Java decompilation | GitHub releases | Obfuscated names: rename as you go |
| dnSpy / ILSpy | .NET decompilation and debugging | GitHub releases | Run in a Windows VM |
| Frida | Runtime hooking on Linux/Android/Windows | `pip install frida-tools` | Version must match the frida-server on devices |
| wabt (wasm2wat, wasm-decompile) | WebAssembly | `apt install wabt` | Browser devtools can debug wasm too |

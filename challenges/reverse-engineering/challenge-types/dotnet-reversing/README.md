# .NET reversing

> **Category:** Reverse Engineering · Language-specific · **Difficulty:** Beginner → Intermediate · **Owner:** P1 · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Java bytecode and Android apps](../java-and-android/README.md) · [Python bytecode (.pyc) reversing](../python-bytecode/README.md)

## Overview

- **What:** .NET assemblies (.exe/.dll, also Unity's `Assembly-CSharp.dll`) contain CIL bytecode and full metadata, so decompilers recover almost the original C#.
- **Objective:** Decompile, read the check, and invert it or patch it.
- **Concepts:** CIL, metadata tables, obfuscators (ConfuserEx), dnSpy debugging.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- `file`: PE32 executable (console) Intel 80386 Mono/.Net assembly.
- Imports only `mscoree.dll` (`_CorExeMain`).
- Unity games: `Managed/Assembly-CSharp.dll`.

## Prerequisites

- C# basics.
- Obfuscated names (`\u0001`) → de4dot first.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| dnSpyEx | Decompile, debug and edit .NET on Windows | open the .exe |
| ILSpy / ilspycmd | Decompile on Linux | `ilspycmd -p -o out app.exe` |
| de4dot | Deobfuscate | `de4dot app.exe` |
| monodis | CIL disassembly with Mono | `monodis app.exe` |

### Scripts and automation

- No lab yet: this environment has no .NET SDK or Mono to build samples. Practise with past CTF .NET crackmes in a Windows VM.

## Solving workflow

1. Confirm .NET (`file`, imports).
2. Deobfuscate if names are garbage (de4dot).
3. Decompile; find the check (search for strings like 'Wrong').
4. Invert the logic, or patch the branch with dnSpy and save.

**If that fails:**
- Native AOT / ReadyToRun builds → much less metadata; treat like a native binary.
- Strings encrypted → debug in dnSpy and read them after decryption.

## Worked example (illustrative, not executed)

**Not executed in this repository** (no .NET toolchain in the lab). Typical session:

1. `file crackme.exe` → `PE32 executable … Mono/.Net assembly`.
2. `ilspycmd crackme.exe > crackme.cs` (or open in dnSpyEx).
3. The decompiled `CheckPassword(string s)` shows e.g. `return Encoding.UTF8.GetBytes(s).Select((b, i) => b ^ key[i % 4]).SequenceEqual(target);`.
4. Copy `key` and `target` into Python and XOR them back.
5. Verify by running the program in a Windows VM (or `mono crackme.exe`).

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Running unknown .NET malware outside a VM: decompile statically first.
- Trusting decompiled output of obfuscated control flow; check the IL.

### Advanced techniques and variations

- Unity IL2CPP builds: use Il2CppDumper to recover metadata, then native reversing.
- Patching IL with dnSpy's *Edit IL Instructions*.

## Quick reference

| Clue / situation | First action |
|---|---|
| `Mono/.Net assembly` | dnSpyEx / ILSpy |
| Garbage names | de4dot first |

# Reverse Engineering practice exercises

Learner-facing only: **no solutions here.** Exercise R*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/reverse-engineering/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

`build.py` generates each crackme from a template in `src/` (the flag is only stored encoded) and compiles it. Run crackmes only inside your lab VM.

| # | Exercise | Type | Level |
|---|---|---|---|
| R01 | [Strings tell the password](#r01-strings-tell-the-password) | [Static string analysis (hard-coded passwords)](../../challenge-types/static-string-analysis/README.md) | Beginner |
| R02 | [XOR is its own inverse](#r02-xor-is-its-own-inverse) | [XOR-encoded checks](../../challenge-types/xor-encoded-check/README.md) | Beginner |
| R03 | [Run it backwards](#r03-run-it-backwards) | [Algorithm reversing (invertible transforms)](../../challenge-types/algorithm-reversing/README.md) | Beginner → Intermediate |
| R04 | [Let z3 do the algebra](#r04-let-z3-do-the-algebra) | [Constraint solving with z3](../../challenge-types/constraint-solving-z3/README.md) | Intermediate |
| R05 | [Bytecode is just another language](#r05-bytecode-is-just-another-language) | [Python bytecode (.pyc) reversing](../../challenge-types/python-bytecode/README.md) | Beginner → Intermediate |
| R06 | [Nobody is watching](#r06-nobody-is-watching) | [Anti-debugging](../../challenge-types/anti-debugging/README.md) | Intermediate |
| R07 | [Unpack before you read](#r07-unpack-before-you-read) | [Packed binaries (UPX and friends)](../../challenge-types/packed-binaries/README.md) | Beginner → Advanced |
| R08 | [Breakpoints see everything](#r08-breakpoints-see-everything) | [Dynamic analysis with gdb](../../challenge-types/dynamic-analysis-gdb/README.md) | Beginner → Intermediate |
| R09 | [No NUL bytes](#r09-no-nul-bytes) | [Go binaries](../../challenge-types/go-binaries/README.md) | Intermediate |
| R10 | [Iterators all the way down](#r10-iterators-all-the-way-down) | [Rust binaries](../../challenge-types/rust-binaries/README.md) | Intermediate |
| R11 | [Read the bytecode](#r11-read-the-bytecode) | [Java bytecode and Android apps](../../challenge-types/java-and-android/README.md) | Beginner → Intermediate |
| R12 | [Hook the eval](#r12-hook-the-eval) | [JavaScript obfuscation](../../challenge-types/javascript-obfuscation/README.md) | Beginner → Intermediate |
| R13 | [Stack machine](#r13-stack-machine) | [WebAssembly (WASM)](../../challenge-types/webassembly/README.md) | Intermediate |
| R14 | [Write a disassembler](#r14-write-a-disassembler) | [Custom VMs and bytecode](../../challenge-types/custom-vm-bytecode/README.md) | Intermediate → Advanced |
| R15 | [Walk every path](#r15-walk-every-path) | [Symbolic execution with angr](../../challenge-types/symbolic-execution-angr/README.md) | Intermediate |
| R16 | [Not a VM, promise](#r16-not-a-vm-promise) | [Anti-VM and environment checks](../../challenge-types/anti-vm-environment-checks/README.md) | Beginner → Intermediate |
| R17 | [Decrypt yourself](#r17-decrypt-yourself) | [Self-modifying code](../../challenge-types/self-modifying-code/README.md) | Intermediate |
| R18 | [Speak the protocol](#r18-speak-the-protocol) | [Network protocol reversing](../../challenge-types/network-protocol-reversing/README.md) | Intermediate |
| R19 | [Secrets in /etc](#r19-secrets-in-etc) | [Firmware analysis](../../challenge-types/firmware-analysis/README.md) | Beginner → Intermediate |
| R20 | [Get rich](#r20-get-rich) | [Game and save-file reversing](../../challenge-types/game-save-files/README.md) | Beginner → Intermediate |
| R21 | [Decrypt offline](#r21-decrypt-offline) | [Malware-style config extraction](../../challenge-types/malware-config-extraction/README.md) | Intermediate |

## R01. Strings tell the password

- **Objective:** Make the crackme print the flag.
- **Category / type:** Reverse Engineering / Static string analysis (hard-coded passwords)
- **Files / target:** `public/01/`
- **Tools:** strings, ltrace or objdump
- **Verify:** your flag matches the one `python3 run_all.py 01` prints in `results/s01.txt`.

<details><summary>Hint 1</summary>

What text is stored in the binary?
</details>
<details><summary>Hint 2</summary>

Which string is passed to strcmp?
</details>

## R02. XOR is its own inverse

- **Objective:** Find the input the crackme accepts.
- **Category / type:** Reverse Engineering / XOR-encoded checks
- **Files / target:** `public/02/`
- **Tools:** Ghidra or objdump + Python
- **Verify:** your flag matches the one `python3 run_all.py 02` prints in `results/s02.txt`.

<details><summary>Hint 1</summary>

Where are the expected bytes and the key stored?
</details>
<details><summary>Hint 2</summary>

Apply the same XOR to the expected bytes.
</details>

## R03. Run it backwards

- **Objective:** Find the accepted input.
- **Category / type:** Reverse Engineering / Algorithm reversing (invertible transforms)
- **Files / target:** `public/03/`
- **Tools:** Ghidra + Python
- **Verify:** your flag matches the one `python3 run_all.py 03` prints in `results/s03.txt`.

<details><summary>Hint 1</summary>

Write down every operation in order.
</details>
<details><summary>Hint 2</summary>

What is the last thing done to the data?
</details>

## R04. Let z3 do the algebra

- **Objective:** Find the input satisfying every check.
- **Category / type:** Reverse Engineering / Constraint solving with z3
- **Files / target:** `public/04/`
- **Tools:** z3-solver, Python
- **Verify:** your flag matches the one `python3 run_all.py 04` prints in `results/s04.txt`.

<details><summary>Hint 1</summary>

Each `if` line is one equation.
</details>
<details><summary>Hint 2</summary>

Constrain each character to printable ASCII.
</details>

## R05. Bytecode is just another language

- **Objective:** Recover the accepted input from `checker.pyc`.
- **Category / type:** Reverse Engineering / Python bytecode (.pyc) reversing
- **Files / target:** `public/05/`
- **Tools:** Python 3.13, dis, marshal
- **Verify:** your flag matches the one `python3 run_all.py 05` prints in `results/s05.txt`.

<details><summary>Hint 1</summary>

The first 16 bytes are a header; the rest is a marshalled code object.
</details>
<details><summary>Hint 2</summary>

Look at the constants and the operations in check().
</details>

## R06. Nobody is watching

- **Objective:** Get the flag although the program refuses debuggers.
- **Category / type:** Reverse Engineering / Anti-debugging
- **Files / target:** `public/06/`
- **Tools:** gdb, objdump, pwntools
- **Verify:** your flag matches the one `python3 run_all.py 06` prints in `results/s06.txt`.

<details><summary>Hint 1</summary>

Which call decides whether a debugger is present?
</details>
<details><summary>Hint 2</summary>

Change the jump after it, in a copy of the file.
</details>

## R07. Unpack before you read

- **Objective:** Find the password and the flag.
- **Category / type:** Reverse Engineering / Packed binaries (UPX and friends)
- **Files / target:** `public/07/`
- **Tools:** upx, strings
- **Verify:** your flag matches the one `python3 run_all.py 07` prints in `results/s07.txt`.

<details><summary>Hint 1</summary>

Why does `strings` show almost nothing?
</details>
<details><summary>Hint 2</summary>

Use the packer's own tool on a copy.
</details>

## R08. Breakpoints see everything

- **Objective:** Read the expected input from memory.
- **Category / type:** Reverse Engineering / Dynamic analysis with gdb
- **Files / target:** `public/08/`
- **Tools:** gdb, objdump
- **Verify:** your flag matches the one `python3 run_all.py 08` prints in `results/s08.txt`.

<details><summary>Hint 1</summary>

How long must the input be to reach the comparison?
</details>
<details><summary>Hint 2</summary>

Which register holds the 2nd argument of memcmp?
</details>

## R09. No NUL bytes

- **Objective:** Find the flag the Go crackme expects.
- **Category / type:** Reverse Engineering / Go binaries
- **Files / target:** `public/09/`
- **Tools:** nm, gdb
- **Verify:** your flag matches the one `python3 run_all.py 09` prints in `results/s09.txt`.

<details><summary>Hint 1</summary>

Which symbols start with `main.`? How big is each?
</details>
<details><summary>Hint 2</summary>

Which runtime function compares two strings?
</details>

## R10. Iterators all the way down

- **Objective:** Recover the flag the Rust crackme expects.
- **Category / type:** Reverse Engineering / Rust binaries
- **Files / target:** `public/10/`
- **Tools:** nm -C, objdump, gdb
- **Verify:** your flag matches the one `python3 run_all.py 10` prints in `results/s10.txt`.

<details><summary>Hint 1</summary>

What does the program print for a short input? What length does it want?
</details>
<details><summary>Hint 2</summary>

Which libc function does slice equality call?
</details>

## R11. Read the bytecode

- **Objective:** Find the input that checker.jar accepts.
- **Category / type:** Reverse Engineering / Java bytecode and Android apps
- **Files / target:** `public/11/`
- **Tools:** unzip, javap
- **Verify:** your flag matches the one `python3 run_all.py 11` prints in `results/s11.txt`.

<details><summary>Hint 1</summary>

Where is the DATA array filled?
</details>
<details><summary>Hint 2</summary>

Write down what check() does to each character, then undo it.
</details>

## R12. Hook the eval

- **Objective:** Find the flag checker.js accepts.
- **Category / type:** Reverse Engineering / JavaScript obfuscation
- **Files / target:** `public/12/`
- **Tools:** node
- **Verify:** your flag matches the one `python3 run_all.py 12` prints in `results/s12.txt`.

<details><summary>Hint 1</summary>

What does the last call before `console.log` do with the decoded string?
</details>
<details><summary>Hint 2</summary>

What if eval only printed its argument?
</details>

## R13. Stack machine

- **Objective:** Find the input check() accepts.
- **Category / type:** Reverse Engineering / WebAssembly (WASM)
- **Files / target:** `public/13/`
- **Tools:** node, a hex viewer, or wabt
- **Verify:** your flag matches the one `python3 run_all.py 13` prints in `results/s13.txt`.

<details><summary>Hint 1</summary>

Which export takes the input? Where does the input go in memory?
</details>
<details><summary>Hint 2</summary>

What is stored in the data segment, and at which offset?
</details>

## R14. Write a disassembler

- **Objective:** Disassemble the VM program and recover the flag.
- **Category / type:** Reverse Engineering / Custom VMs and bytecode
- **Files / target:** `public/14/`
- **Tools:** Ghidra/objdump, Python
- **Verify:** your flag matches the one `python3 run_all.py 14` prints in `results/s14.txt`.

<details><summary>Hint 1</summary>

What does each case of the switch do to `acc`?
</details>
<details><summary>Hint 2</summary>

Where is the bytecode stored, and how many bytes does each instruction take?
</details>

## R15. Walk every path

- **Objective:** Recover the flag with symbolic execution (or by hand, if you like pain).
- **Category / type:** Reverse Engineering / Symbolic execution with angr
- **Files / target:** `public/15/`
- **Tools:** angr
- **Verify:** your flag matches the one `python3 run_all.py 15` prints in `results/s15.txt`.

<details><summary>Hint 1</summary>

What does the program print on success?
</details>
<details><summary>Hint 2</summary>

Which outputs mean the path is a dead end?
</details>

## R16. Not a VM, promise

- **Objective:** Make the sample print its secret.
- **Category / type:** Reverse Engineering / Anti-VM and environment checks
- **Files / target:** `public/16/`
- **Tools:** strings, objdump/readelf, dd
- **Verify:** your flag matches the one `python3 run_all.py 16` prints in `results/s16.txt`.

<details><summary>Hint 1</summary>

Which function decides whether you're in a VM?
</details>
<details><summary>Hint 2</summary>

What is the smallest change that makes it always say no?
</details>

## R17. Decrypt yourself

- **Objective:** Recover the flag from the encrypted check().
- **Category / type:** Reverse Engineering / Self-modifying code
- **Files / target:** `public/17/`
- **Tools:** gdb, objdump
- **Verify:** your flag matches the one `python3 run_all.py 17` prints in `results/s17.txt`.

<details><summary>Hint 1</summary>

What happens to check()'s bytes before it is called?
</details>
<details><summary>Hint 2</summary>

Can you stop the program right after that?
</details>

## R18. Speak the protocol

- **Objective:** Get the flag from the device service.
- **Category / type:** Reverse Engineering / Network protocol reversing
- **Files / target:** `public/18/client` and `127.0.0.1:62018` (start with `python3 run_all.py --serve`)
- **Tools:** objdump/Ghidra, Python or ncat
- **Verify:** your flag matches the one `python3 run_all.py 18` prints in `results/s18.txt`.

<details><summary>Hint 1</summary>

What does send_pkt() put in each of the first four bytes?
</details>
<details><summary>Hint 2</summary>

How is the last byte of a packet computed?
</details>

## R19. Secrets in /etc

- **Objective:** Recover the router's admin password.
- **Category / type:** Reverse Engineering / Firmware analysis
- **Files / target:** `public/19/`
- **Tools:** xxd, grep, dd, tar (or binwalk)
- **Verify:** your flag matches the one `python3 run_all.py 19` prints in `results/s19.txt`.

<details><summary>Hint 1</summary>

Where does the compressed data start?
</details>
<details><summary>Hint 2</summary>

The web interface has to decode the stored password somehow.
</details>

## R20. Get rich

- **Objective:** Make the game sell you the flag.
- **Category / type:** Reverse Engineering / Game and save-file reversing
- **Files / target:** `public/20/`
- **Tools:** xxd, dd, crc32 (or Python)
- **Verify:** your flag matches the one `python3 run_all.py 20` prints in `results/s20.txt`.

<details><summary>Hint 1</summary>

Which bytes hold the gold?
</details>
<details><summary>Hint 2</summary>

What does the game check before it trusts the file?
</details>

## R21. Decrypt offline

- **Objective:** Extract the implant's configuration without running it.
- **Category / type:** Reverse Engineering / Malware-style config extraction
- **Files / target:** `public/21/`
- **Tools:** objdump/Ghidra, Python or openssl
- **Verify:** your flag matches the one `python3 run_all.py 21` prints in `results/s21.txt`.

<details><summary>Hint 1</summary>

Which array looks random, and how big is it?
</details>
<details><summary>Hint 2</summary>

Where does the key come from if it isn't in `strings`?
</details>

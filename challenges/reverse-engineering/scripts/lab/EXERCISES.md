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

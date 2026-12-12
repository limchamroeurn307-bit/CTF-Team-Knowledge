# PWN practice exercises

Learner-facing only: **no solutions here.** Exercise P*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/pwn/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

Binaries are compiled from `src/` by `build.py` with the protections each type needs. Exploits run them locally with pwntools; nothing listens on the network.

| # | Exercise | Type | Level |
|---|---|---|---|
| P01 | [Return to win](#p01-return-to-win) | [ret2win (stack overflow to a win function)](../../challenge-types/ret2win/README.md) | Beginner |
| P02 | [Become admin](#p02-become-admin) | [Stack variable overwrite](../../challenge-types/stack-variable-overwrite/README.md) | Beginner |
| P03 | [Your code on their stack](#p03-your-code-on-their-stack) | [Shellcode injection](../../challenge-types/shellcode-injection/README.md) | Beginner → Intermediate |
| P04 | [Percent-p reads the stack](#p04-percent-p-reads-the-stack) | [Format string vulnerabilities](../../challenge-types/format-string/README.md) | Beginner → Advanced |
| P05 | [Leak, then return to libc](#p05-leak-then-return-to-libc) | [ret2libc (leak libc, return to system)](../../challenge-types/ret2libc/README.md) | Intermediate |
| P06 | [Gadgets all the way down](#p06-gadgets-all-the-way-down) | [ROP chains (ret2syscall)](../../challenge-types/rop-chains/README.md) | Intermediate |
| P07 | [Minus one is very large](#p07-minus-one-is-very-large) | [Integer overflow and signedness bugs](../../challenge-types/integer-overflow/README.md) | Beginner → Intermediate |
| P08 | [Keep the canary alive](#p08-keep-the-canary-alive) | [Stack canary bypass](../../challenge-types/stack-canary-bypass/README.md) | Intermediate |

## P01. Return to win

- **Objective:** Make `chall` print the flag.
- **Category / type:** PWN / ret2win (stack overflow to a win function)
- **Files / target:** `public/01/`
- **Tools:** pwntools, objdump or gdb
- **Verify:** your flag matches the one `python3 run_all.py 01` prints in `results/s01.txt`.

<details><summary>Hint 1</summary>

How far is the buffer from the saved return address?
</details>
<details><summary>Hint 2</summary>

If it crashes inside win, think about stack alignment.
</details>

## P02. Become admin

- **Objective:** Make the program treat you as admin.
- **Category / type:** PWN / Stack variable overwrite
- **Files / target:** `public/02/`
- **Tools:** pwntools or Python
- **Verify:** your flag matches the one `python3 run_all.py 02` prints in `results/s02.txt`.

<details><summary>Hint 1</summary>

What lies right after `username` in memory?
</details>
<details><summary>Hint 2</summary>

How is 0xc0ffee stored in memory on x86?
</details>

## P03. Your code on their stack

- **Objective:** Run your own shellcode to print the flag.
- **Category / type:** PWN / Shellcode injection
- **Files / target:** `public/03/`
- **Tools:** pwntools (shellcraft, asm)
- **Verify:** your flag matches the one `python3 run_all.py 03` prints in `results/s03.txt`.

<details><summary>Hint 1</summary>

The program tells you where your input is.
</details>
<details><summary>Hint 2</summary>

Put the code first, then return to its address.
</details>

## P04. Percent-p reads the stack

- **Objective:** Make the echo service reveal the flag.
- **Category / type:** PWN / Format string vulnerabilities
- **Files / target:** `public/04/`
- **Tools:** pwntools or nc
- **Verify:** your flag matches the one `python3 run_all.py 04` prints in `results/s04.txt`.

<details><summary>Hint 1</summary>

What does `%p` print?
</details>
<details><summary>Hint 2</summary>

Use positional `%N$p` and decode each word as little-endian text.
</details>

## P05. Leak, then return to libc

- **Objective:** Get a shell and read flag.txt.
- **Category / type:** PWN / ret2libc (leak libc, return to system)
- **Files / target:** `public/05/`
- **Tools:** pwntools (ELF, ROP), gdb
- **Verify:** your flag matches the one `python3 run_all.py 05` prints in `results/s05.txt`.

<details><summary>Hint 1</summary>

You can make the program call puts with any argument.
</details>
<details><summary>Hint 2</summary>

After the leak, return to main and send a second payload.
</details>

## P06. Gadgets all the way down

- **Objective:** Get a shell from the static binary.
- **Category / type:** PWN / ROP chains (ret2syscall)
- **Files / target:** `public/06/`
- **Tools:** pwntools ROP, ROPgadget
- **Verify:** your flag matches the one `python3 run_all.py 06` prints in `results/s06.txt`.

<details><summary>Hint 1</summary>

Which registers does execve need?
</details>
<details><summary>Hint 2</summary>

Where can you put the string "/bin/sh"?
</details>

## P07. Minus one is very large

- **Objective:** Get the program to run win().
- **Category / type:** PWN / Integer overflow and signedness bugs
- **Files / target:** `public/07/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 07` prints in `results/s07.txt`.

<details><summary>Hint 1</summary>

Which values pass the `len > 64` check?
</details>
<details><summary>Hint 2</summary>

What does -1 become as an unsigned size?
</details>

## P08. Keep the canary alive

- **Objective:** Run win() despite the stack canary.
- **Category / type:** PWN / Stack canary bypass
- **Files / target:** `public/08/`
- **Tools:** pwntools, gdb
- **Verify:** your flag matches the one `python3 run_all.py 08` prints in `results/s08.txt`.

<details><summary>Hint 1</summary>

The first input is printed with printf. What can you leak?
</details>
<details><summary>Hint 2</summary>

Write the leaked value back exactly where it was.
</details>

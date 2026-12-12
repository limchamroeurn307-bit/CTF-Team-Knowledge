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
| P09 | [Freed but not forgotten](#p09-freed-but-not-forgotten) | [Heap use-after-free (UAF)](../../challenge-types/heap-use-after-free/README.md) | Beginner → Intermediate |
| P10 | [Free it twice](#p10-free-it-twice) | [Heap double free (tcache dup)](../../challenge-types/heap-double-free/README.md) | Intermediate |
| P11 | [Point malloc anywhere](#p11-point-malloc-anywhere) | [Tcache poisoning (arbitrary allocation)](../../challenge-types/tcache-poisoning/README.md) | Intermediate → Advanced |
| P12 | [Into the next chunk](#p12-into-the-next-chunk) | [Heap overflow (adjacent chunk corruption)](../../challenge-types/heap-overflow/README.md) | Beginner → Intermediate |
| P13 | [One leak is enough](#p13-one-leak-is-enough) | [Defeating PIE with a leak](../../challenge-types/pie-leak/README.md) | Intermediate |
| P14 | [Two bytes and some luck](#p14-two-bytes-and-some-luck) | [Partial overwrite (PIE without a leak)](../../challenge-types/partial-overwrite/README.md) | Intermediate |
| P15 | [Exit means win](#p15-exit-means-win) | [GOT overwrite](../../challenge-types/got-overwrite/README.md) | Intermediate |
| P16 | [Move the stack](#p16-move-the-stack) | [Stack pivot (leave; ret)](../../challenge-types/stack-pivot/README.md) | Intermediate → Advanced |
| P17 | [One too many](#p17-one-too-many) | [Off-by-one errors](../../challenge-types/off-by-one/README.md) | Beginner |
| P18 | [No shell needed](#p18-no-shell-needed) | [seccomp sandboxes and ORW shellcode](../../challenge-types/seccomp-orw/README.md) | Intermediate |
| P19 | [One frame sets everything](#p19-one-frame-sets-everything) | [Sigreturn-oriented programming (SROP)](../../challenge-types/srop/README.md) | Intermediate → Advanced |
| P20 | [Let the linker do it](#p20-let-the-linker-do-it) | [ret2dlresolve](../../challenge-types/ret2dlresolve/README.md) | Advanced |
| P21 | [Checked, then swapped](#p21-checked-then-swapped) | [Race conditions (TOCTOU)](../../challenge-types/race-condition-toctou/README.md) | Intermediate |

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

## P09. Freed but not forgotten

- **Objective:** Make `greet` call `win`.
- **Category / type:** PWN / Heap use-after-free (UAF)
- **Files / target:** `public/09/`
- **Tools:** pwntools or a shell pipe
- **Verify:** your flag matches the one `python3 run_all.py 09` prints in `results/s09.txt`.

<details><summary>Hint 1</summary>

What size is the user struct, and what size is a note?
</details>
<details><summary>Hint 2</summary>

After a free, which chunk does the next malloc of that size return?
</details>

## P10. Free it twice

- **Objective:** Make `check role` print the flag.
- **Category / type:** PWN / Heap double free (tcache dup)
- **Files / target:** `public/10/`
- **Tools:** pwntools or a shell pipe
- **Verify:** your flag matches the one `python3 run_all.py 10` prints in `results/s10.txt`.

<details><summary>Hint 1</summary>

What happens if you simply free note 0 twice?
</details>
<details><summary>Hint 2</summary>

Which 8 bytes does glibc check to detect a double free, and can you change them?
</details>

## P11. Point malloc anywhere

- **Objective:** Set `target` to 0xdeadbeef and unlock the flag.
- **Category / type:** PWN / Tcache poisoning (arbitrary allocation)
- **Files / target:** `public/11/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 11` prints in `results/s11.txt`.

<details><summary>Hint 1</summary>

Free two notes and show the first one. What is that number?
</details>
<details><summary>Hint 2</summary>

glibc stores next pointers XORed with something. With what?
</details>

## P12. Into the next chunk

- **Objective:** Make the scheduled job print the flag.
- **Category / type:** PWN / Heap overflow (adjacent chunk corruption)
- **Files / target:** `public/12/`
- **Tools:** pwntools or printf/perl
- **Verify:** your flag matches the one `python3 run_all.py 12` prints in `results/s12.txt`.

<details><summary>Hint 1</summary>

The program tells you both chunk addresses. How far apart are they?
</details>
<details><summary>Hint 2</summary>

What sits between the end of the name and the start of the command?
</details>

## P13. One leak is enough

- **Objective:** Leak, compute the base, return into win.
- **Category / type:** PWN / Defeating PIE with a leak
- **Files / target:** `public/13/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 13` prints in `results/s13.txt`.

<details><summary>Hint 1</summary>

Which index of items[] lies beyond the array, at the return address?
</details>
<details><summary>Hint 2</summary>

Is the leaked value always the same in its last three hex digits?
</details>

## P14. Two bytes and some luck

- **Objective:** Reach win() without leaking anything.
- **Category / type:** PWN / Partial overwrite (PIE without a leak)
- **Files / target:** `public/14/`
- **Tools:** pwntools or a bash loop
- **Verify:** your flag matches the one `python3 run_all.py 14` prints in `results/s14.txt`.

<details><summary>Hint 1</summary>

Which part of an address stays the same between runs?
</details>
<details><summary>Hint 2</summary>

How many runs do you expect to need?
</details>

## P15. Exit means win

- **Objective:** Make the program's exit() call print the flag.
- **Category / type:** PWN / GOT overwrite
- **Files / target:** `public/15/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 15` prints in `results/s15.txt`.

<details><summary>Hint 1</summary>

Which function does the program call after printf?
</details>
<details><summary>Hint 2</summary>

Where does that call look up its target address?
</details>

## P16. Move the stack

- **Objective:** Run a chain from the profile buffer.
- **Category / type:** PWN / Stack pivot (leave; ret)
- **Files / target:** `public/16/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 16` prints in `results/s16.txt`.

<details><summary>Hint 1</summary>

How many bytes past the buffer can you write, and what do they overwrite?
</details>
<details><summary>Hint 2</summary>

What does `leave` do to rsp?
</details>

## P17. One too many

- **Objective:** Become admin.
- **Category / type:** PWN / Off-by-one errors
- **Files / target:** `public/17/`
- **Tools:** Shell or pwntools
- **Verify:** your flag matches the one `python3 run_all.py 17` prints in `results/s17.txt`.

<details><summary>Hint 1</summary>

How many bytes does the loop really copy?
</details>
<details><summary>Hint 2</summary>

What is stored right after name[32]?
</details>

## P18. No shell needed

- **Objective:** Print flag.txt from inside the sandbox.
- **Category / type:** PWN / seccomp sandboxes and ORW shellcode
- **Files / target:** `public/18/`
- **Tools:** pwntools shellcraft
- **Verify:** your flag matches the one `python3 run_all.py 18` prints in `results/s18.txt`.

<details><summary>Hint 1</summary>

Try a normal shell first. What happens?
</details>
<details><summary>Hint 2</summary>

Which three syscalls are enough to print a file?
</details>

## P19. One frame sets everything

- **Objective:** Get a shell and read flag.txt.
- **Category / type:** PWN / Sigreturn-oriented programming (SROP)
- **Files / target:** `public/19/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 19` prints in `results/s19.txt`.

<details><summary>Hint 1</summary>

Which syscall restores every register from the stack?
</details>
<details><summary>Hint 2</summary>

Which register must hold its number?
</details>

## P20. Let the linker do it

- **Objective:** Get a shell without leaking anything.
- **Category / type:** PWN / ret2dlresolve
- **Files / target:** `public/20/`
- **Tools:** pwntools
- **Verify:** your flag matches the one `python3 run_all.py 20` prints in `results/s20.txt`.

<details><summary>Hint 1</summary>

Which functions does the binary import? Can any of them print?
</details>
<details><summary>Hint 2</summary>

How does the program find read() the first time it calls it?
</details>

## P21. Checked, then swapped

- **Objective:** Make the checker print flag.txt.
- **Category / type:** PWN / Race conditions (TOCTOU)
- **Files / target:** `public/21/`
- **Tools:** bash
- **Verify:** your flag matches the one `python3 run_all.py 21` prints in `results/s21.txt`.

<details><summary>Hint 1</summary>

What does the program check, and when does it open the file?
</details>
<details><summary>Hint 2</summary>

Can the file change between those two moments?
</details>

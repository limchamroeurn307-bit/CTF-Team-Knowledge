# PWN tools

Owner: P3. Type guides: [`../challenge-types/`](../challenge-types/). Tested team scripts: [`../scripts/`](../scripts/README.md).

> Run challenge binaries only in a VM/container you can throw away. Never run unknown binaries on your main machine.

## First 15 minutes
| Min | Action |
|---|---|
| 0–2 | `file ./chall`, `checksec --file=./chall` (or `python3 challenges/pwn/scripts/pwn_triage.py ./chall`) |
| 2–6 | Open in Ghidra/IDA/Binary Ninja: find the input call, buffer sizes, win/flag functions, printf of user data |
| 6–8 | Run it locally with long input and with `%p.%p.%p`: crash? leak? |
| 8–10 | Offset: `find_offset.py ./chall` (static) and confirm with `--cyclic` |
| 10–15 | Pick the technique (table below); `exploit_template.py ./chall > exploit.py`; get it working locally, then `REMOTE` |

## Protections → technique
| Protections / situation | Go to |
|---|---|
| No canary, no PIE, `win()` exists | [ret2win](../challenge-types/ret2win/README.md) |
| Check on a variable next to the buffer | [Stack variable overwrite](../challenge-types/stack-variable-overwrite/README.md) |
| NX off (executable stack) | [Shellcode injection](../challenge-types/shellcode-injection/README.md) |
| `%p` in your input prints hex | [Format string](../challenge-types/format-string/README.md) |
| NX on, dynamic, no win | [ret2libc](../challenge-types/ret2libc/README.md) |
| Static binary, NX on | [ROP chains](../challenge-types/rop-chains/README.md) |
| Length/quantity prompt, negative numbers accepted | [Integer overflow](../challenge-types/integer-overflow/README.md) |
| `stack smashing detected` | [Stack canary bypass](../challenge-types/stack-canary-bypass/README.md) |
| PIE on | Leak a code address first (format string / partial overwrite), then base = leak − offset |
| `malloc`/`free` menu (add/delete/show/edit) | Heap types: guides planned (UAF, double free, tcache poisoning) |

## Tool notes
| Tool | Use it for | Install / key command | Pitfalls |
|---|---|---|---|
| pwntools | Exploit scripting, packing, ELF/ROP helpers, shellcraft, remote I/O | `pip install pwntools` | Use `sendlineafter` to stay in sync; `context.log_level='debug'` to see bytes |
| gdb + pwndbg (or GEF) | Debugging crashes, `cyclic`, `telescope $rsp`, `vmmap` | `git clone https://github.com/pwndbg/pwndbg && ./setup.sh` | The stack shifts slightly under gdb (environment) |
| checksec | Protection overview | `checksec --file=./chall` | Over-reports canary/NX on static binaries |
| Ghidra / IDA Free / Binary Ninja | Decompile to find the bug | GUI | Variable sizes in decompilers can be wrong: check the assembly (`[rbp-X]`) |
| objdump | Quick disassembly | `objdump -d -M intel ./chall` | No symbols in stripped binaries |
| ROPgadget / ropper | Gadget search | `ROPgadget --binary ./chall --only "pop\|ret"` | Gadgets with side effects (extra pops) need padding |
| one_gadget | Single-address shells in libc | `gem install one_gadget; one_gadget libc.so.6` | Constraints (rsp alignment, NULL registers) must hold |
| pwninit / patchelf | Run with the challenge's libc + loader | `pwninit` in the challenge folder | Always test with the provided libc |
| libc.rip / libc-database | Identify unknown libc from leaks | web / `./find puts 0x...` | Needs the last 3 hex digits of 2+ functions |

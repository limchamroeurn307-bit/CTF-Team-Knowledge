#include "common.h"
/* Statically linked, NX on, no win(): build execve("/bin/sh", 0, 0) from gadgets.
   Static glibc 2.39 (CET build) has almost no clean `pop reg; ret` gadgets, so - like the older
   toolchains most CTF binaries are built with - we provide them. Check with ROPgadget first. */
void gadgets(void) { __asm__("pop %rdi; ret; pop %rsi; ret; pop %rdx; ret"); }
void vuln(void) {
    char buf[48];
    puts("ROP me if you can:");
    read(0, buf, 1024);
}

int main(void) { setup(); vuln(); return 0; }

#include "common.h"
/* NX on, no win(): leak a libc address, then return into system("/bin/sh").
   gcc >= 12 no longer emits __libc_csu_init, so (like many CTF binaries) we ship a `pop rdi; ret` helper. */
void helper(void) { __asm__("pop %rdi; ret"); }
void vuln(void) {
    char buf[32];
    puts("Tell me a story:");
    gets(buf);
}

int main(void) { setup(); vuln(); puts("The end."); return 0; }

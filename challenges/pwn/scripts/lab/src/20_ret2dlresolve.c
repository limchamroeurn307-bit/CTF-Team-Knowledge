#include <unistd.h>
/* ret2dlresolve: no output functions to leak libc, only read(). With lazy binding (partial RELRO, no PIE)
   the dynamic linker can be tricked into resolving system() from fake structures we write into .bss.
   gcc >= 12 emits no __libc_csu_init, so (like many CTF binaries) we ship argument gadgets. */
void gadgets(void) { __asm__("pop %rdi; ret; pop %rsi; ret; pop %rdx; ret"); }
void vuln(void) {
    char buf[32];
    read(0, buf, 0x200);                                                            /* BUG */
}
int main(void) { vuln(); return 0; }

#include "common.h"
/* Sigreturn-oriented programming: almost no gadgets, but 'syscall; ret' and 'pop rax; ret' exist.
   rt_sigreturn (syscall 15) loads every register from a frame on the stack: set them for execve. */
const char shell[] = "/bin/sh";
void gadgets(void) { __asm__("pop %rax; ret; syscall; ret"); }
void vuln(void) {
    char buf[32];
    puts("Say something:");
    read(0, buf, 0x400);                                                            /* BUG */
}
int main(void) { setup(); vuln(); return 0; }

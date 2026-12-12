#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <sys/mman.h>
#include <unistd.h>
/* Self-modifying code: check() lives in its own section and is XOR-encrypted in the file (build.py does that
   after compiling). At runtime the program makes the page writable, decrypts check() and calls it.
   Static disassembly of check() is garbage; dump it after decryption. */
extern unsigned char __start_secret[], __stop_secret[];
__attribute__((section("secret"), noinline)) int check(const char *s) {
    char f[@N@ + 1];
@BUILD@
    f[@N@] = 0;
    return strcmp(s, f) == 0;
}
int main(void) {
    char in[128] = {0};
    uintptr_t page = (uintptr_t)__start_secret & ~(uintptr_t)0xfff;
    mprotect((void *)page, (size_t)(__stop_secret - (unsigned char *)page) + 0x1000, PROT_READ | PROT_WRITE | PROT_EXEC);
    for (unsigned char *p = __start_secret; p < __stop_secret; p++) *p ^= 0xA7;   /* decrypt */
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    puts(check(in) ? "Correct!" : "Nope.");
    return 0;
}

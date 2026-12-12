#define WITH_FLAG_FUNCTION
#include "common.h"
/* Tcache poisoning: use-after-free read + write on 0x40-byte notes. Corrupt a freed chunk's next pointer
   so malloc returns a chunk on top of the global 'target'. glibc >= 2.32 mangles next pointers
   (safe-linking: stored = (address_of_field >> 12) ^ pointer), so leak the heap first. */
long target __attribute__((aligned(16))) = 0;
static char *notes[4];
int main(void) {
    setup();
    for (;;) {
        int c = 0, i = 0;
        printf("1) alloc  2) free  3) edit  4) show  5) unlock  6) quit\n> ");
        if (scanf("%d%*c", &c) != 1) return 0;
        if (c >= 1 && c <= 4) { printf("index: "); if (scanf("%d%*c", &i) != 1 || i < 0 || i > 3) continue; }
        if (c == 1) { notes[i] = malloc(0x38); puts("ok"); }
        else if (c == 2 && notes[i]) { free(notes[i]); puts("freed"); }           /* BUG: pointer kept */
        else if (c == 3 && notes[i]) { printf("data: "); read(0, notes[i], 0x38); }
        else if (c == 4 && notes[i]) { write(1, notes[i], 8); puts(""); }          /* raw 8 bytes */
        else if (c == 5) { if (target == 0xdeadbeef) print_flag(); else printf("target = %#lx\n", target); }
        else if (c == 6) return 0;
    }
}

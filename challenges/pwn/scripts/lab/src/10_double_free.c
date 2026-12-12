#define WITH_FLAG_FUNCTION
#include "common.h"
/* Double free: notes are freed without clearing the pointer and can still be edited.
   glibc's tcache refuses an obvious double free by checking the 'key' field (bytes 8-15 of the freed chunk),
   but edit-after-free can erase that key first. Two later allocations then return the same chunk. */
struct profile { char name[32]; long role; };                       /* 40 bytes -> 0x30 chunk */
static char *notes[4];
static struct profile *prof;
int main(void) {
    setup();
    for (;;) {
        int c = 0, i = 0;
        printf("1) new note  2) free note  3) edit note  4) new profile  5) check role  6) quit\n> ");
        if (scanf("%d%*c", &c) != 1) return 0;
        if (c >= 1 && c <= 3) { printf("index: "); if (scanf("%d%*c", &i) != 1 || i < 0 || i > 3) continue; }
        if (c == 1) { notes[i] = malloc(40); puts("ok"); }
        else if (c == 2 && notes[i]) { free(notes[i]); puts("freed"); }           /* BUG: pointer kept */
        else if (c == 3 && notes[i]) { printf("data: "); read(0, notes[i], 40); }  /* BUG: works after free */
        else if (c == 4) { prof = malloc(sizeof *prof); strcpy(prof->name, "guest"); prof->role = 0; puts("profile created"); }
        else if (c == 5 && prof) { if (prof->role == 0x1337) print_flag(); else printf("role %ld: not admin\n", prof->role); }
        else if (c == 6) return 0;
    }
}

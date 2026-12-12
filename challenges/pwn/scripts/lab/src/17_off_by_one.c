#define WITH_FLAG_FUNCTION
#include "common.h"
/* Off-by-one: the copy loop uses <= instead of <, writing one byte past name[] into is_admin. */
struct account { char name[32]; int is_admin; };
int main(void) {
    struct account a = { .is_admin = 0 };
    setup();
    printf("Username (max 32): ");
    for (int i = 0; i <= 32; i++) {                                                 /* BUG: <= */
        int ch = getchar();
        if (ch == '\n' || ch == EOF) break;
        a.name[i] = (char)ch;
    }
    if (a.is_admin) print_flag(); else puts("Welcome, regular user.");
    return 0;
}

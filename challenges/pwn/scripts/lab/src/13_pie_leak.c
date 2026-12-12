#define WITH_FLAG_FUNCTION
#include "common.h"
/* PIE: code addresses are random, but the low 12 bits and the distances between functions are fixed.
   'show' reads items[idx] without a bounds check, so it leaks the saved return address (into main). */
void win(void) { print_flag(); }
void vuln(void) {
    long items[4] = {11, 22, 33, 44};
    char buf[32];
    int idx = 0;
    printf("Which item? ");
    if (scanf("%d%*c", &idx) != 1) return;
    printf("item %d = %#lx\n", idx, items[idx]);                                   /* BUG: no bounds check */
    printf("Comment: ");
    gets(buf);                                                                      /* BUG */
}
int main(void) { setup(); vuln(); puts("bye"); return 0; }

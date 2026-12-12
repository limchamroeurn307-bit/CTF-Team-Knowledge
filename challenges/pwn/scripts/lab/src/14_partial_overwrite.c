#define WITH_FLAG_FUNCTION
#include "common.h"
/* PIE, no leak: read() can only reach the two lowest bytes of the saved return address.
   The lowest 12 bits of win() are known from the binary; the next 4 bits are random (1 in 16). */
void win(void) { print_flag(); }
void vuln(void) {
    char buf[32];
    printf("Data: ");
    read(0, buf, 32 + 8 + 2);                                                       /* BUG: 2 bytes too many */
}
int main(void) { setup(); vuln(); puts("bye"); return 0; }

#define WITH_FLAG_FUNCTION
#include "common.h"
/* Signed length check, unsigned use: -1 passes "len <= 64" and becomes a huge read size. */
void win(void) { puts("Length checks are hard."); print_flag(); exit(0); }

/* reads up to n bytes, one at a time, stopping early at end of input */
void read_n(char *dst, size_t n) {
    for (size_t i = 0; i < n; i++)
        if (read(0, &dst[i], 1) != 1) break;
}

void vuln(void) {
    char buf[64];
    int len;
    printf("How many bytes will you send (max 64)? ");
    if (scanf("%d", &len) != 1) exit(1);
    getchar();
    if (len > 64) { puts("Too long!"); exit(1); }
    printf("Send %d bytes: ", len);
    read_n(buf, (size_t)len);          /* (size_t)-1 = 0xffffffffffffffff */
}

int main(void) { setup(); vuln(); puts("Bye."); return 0; }

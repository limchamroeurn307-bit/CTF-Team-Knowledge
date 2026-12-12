#define WITH_FLAG_FUNCTION
#include "common.h"
/* GOT overwrite: partial RELRO keeps the GOT writable; a format string write turns exit@GOT into win. */
void win(void) { print_flag(); _exit(0); }
int main(void) {
    char buf[128];
    setup();
    printf("Feedback: ");
    fgets(buf, sizeof buf, stdin);
    printf(buf);                                                                    /* BUG */
    puts("");
    exit(0);
}

#include "common.h"
/* The flag sits in a stack buffer; user input is used as the printf format. */
int main(void) {
    setup();
    char secret[64] = {0};
    char input[64];
    FILE *fp = fopen("flag.txt", "r");
    if (!fp) { puts("flag.txt missing"); return 1; }
    fgets(secret, sizeof secret, fp);
    printf("Echo service. Say something: ");
    fgets(input, sizeof input, stdin);
    printf(input);                     /* format string bug */
    puts("");
    return 0;
}

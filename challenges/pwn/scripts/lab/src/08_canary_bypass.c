#define WITH_FLAG_FUNCTION
#include "common.h"
/* Stack canary on: leak it with a format string, then overflow while keeping it intact. */
void win(void) { puts("Canary preserved."); print_flag(); exit(0); }

void vuln(void) {
    char buf[72];
    printf("Name: ");
    fgets(buf, sizeof buf, stdin);
    printf("Hi ");
    printf(buf);                       /* leak */
    printf("Now your message: ");
    gets(buf);                         /* overflow */
}

int main(void) { setup(); vuln(); puts("Bye."); return 0; }

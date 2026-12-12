#define WITH_FLAG_FUNCTION
#include "common.h"
/* ret2win: overflow a stack buffer and return into win(). Built: no canary, no PIE. */
void win(void) { puts("You reached win()!"); print_flag(); exit(0); }

void vuln(void) {
    char name[64];
    printf("What's your name? ");
    gets(name);                       /* no length limit */
    printf("Hello, %s\n", name);
}

int main(void) { setup(); vuln(); puts("Bye."); return 0; }

#define WITH_FLAG_FUNCTION
#include "common.h"
/* Stack pivot: the overflow reaches only saved rbp + return address (16 bytes), too little for a chain.
   But the program first stores a long 'profile' in a global buffer: build the chain there and move rsp to it
   with leave; ret. */
char profile[0x1000];
void win(void) { print_flag(); }
void vuln(void) {
    char buf[32];
    printf("Profile: ");
    read(0, profile, sizeof profile);
    printf("Short bio: ");
    read(0, buf, 32 + 16);                                                          /* BUG: 16 bytes too many */
}
int main(void) { setup(); vuln(); puts("bye"); return 0; }

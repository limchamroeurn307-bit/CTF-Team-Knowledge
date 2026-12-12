#define WITH_FLAG_FUNCTION
#include "common.h"
/* Overwrite a neighbouring variable: the struct fixes the memory order. */
struct account { char username[32]; unsigned int role; };

int main(void) {
    setup();
    struct account acc;
    acc.role = 0x1;                     /* 1 = guest */
    printf("Username: ");
    gets(acc.username);
    printf("role = 0x%08x\n", acc.role);
    if (acc.role == 0xc0ffee) { puts("Welcome, admin."); print_flag(); }
    else puts("Guests can't see the flag.");
    return 0;
}

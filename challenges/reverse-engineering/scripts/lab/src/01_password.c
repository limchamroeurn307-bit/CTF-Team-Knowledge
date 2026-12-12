#include <stdio.h>
#include <string.h>
/* The password is stored in plain text; the flag only XOR-encoded (so `strings` shows the password, not the flag). */
static const unsigned char enc[] = { @ENC@ };
int main(void) {
    char pw[64];
    printf("Password: ");
    if (!fgets(pw, sizeof pw, stdin)) return 1;
    pw[strcspn(pw, "\n")] = 0;
    if (strcmp(pw, "@PASSWORD@") != 0) { puts("Wrong password."); return 1; }
    for (int i = 0; i < @N@; i++) putchar(enc[i] ^ @KEY@);
    putchar('\n');
    return 0;
}

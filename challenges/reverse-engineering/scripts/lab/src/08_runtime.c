#include <stdio.h>
#include <string.h>
/* Stripped binary. The expected value only exists at runtime (two arrays XORed together). */
static const unsigned char a[] = { @A@ };
static const unsigned char b[] = { @B@ };
int main(void) {
    char in[128]; char expect[128];
    for (int i = 0; i < @N@; i++) expect[i] = a[i] ^ b[i];
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    puts(strlen(in) == @N@ && memcmp(in, expect, @N@) == 0 ? "Correct!" : "Nope.");
    return 0;
}

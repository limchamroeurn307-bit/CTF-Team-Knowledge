#include <stdio.h>
#include <string.h>
/* Many arithmetic constraints on the input characters: easier to solve than to reverse by hand. */
int check(const unsigned char *s) {
@CHECKS@
    return 1;
}
int main(void) {
    char in[128];
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    if (strlen(in) != @N@) { puts("Nope (length)."); return 1; }
    puts(check((unsigned char *)in) ? "Correct!" : "Nope.");
    return 0;
}

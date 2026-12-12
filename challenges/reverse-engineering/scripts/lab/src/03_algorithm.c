#include <stdio.h>
#include <string.h>
/* Each character goes through add-index, XOR, rotate; the result is reversed and compared. */
const unsigned char target[] = { @TARGET@ };
void transform(const unsigned char *in, unsigned char *out, int n) {
    unsigned char tmp[128];
    for (int i = 0; i < n; i++) {
        unsigned char x = (unsigned char)(in[i] + 3 * i);
        x ^= 0x5A;
        x = (unsigned char)((x << 1) | (x >> 7));
        tmp[i] = x;
    }
    for (int i = 0; i < n; i++) out[i] = tmp[n - 1 - i];
}
int main(void) {
    char in[128]; unsigned char out[128];
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    int n = strlen(in);
    if (n != @N@) { puts("Nope (length)."); return 1; }
    transform((unsigned char *)in, out, n);
    puts(memcmp(out, target, n) == 0 ? "Correct!" : "Nope.");
    return 0;
}

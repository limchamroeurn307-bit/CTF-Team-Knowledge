#include <stdio.h>
#include <string.h>
/* Input is XORed with a 4-byte key and compared with a stored array. */
const unsigned char expected[] = { @ENC@ };
const char key[] = "K3y!";
int main(void) {
    char in[128];
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    if (strlen(in) != @N@) { puts("Nope (length)."); return 1; }
    for (int i = 0; i < @N@; i++)
        if ((unsigned char)(in[i] ^ key[i % 4]) != expected[i]) { puts("Nope."); return 1; }
    puts("Correct!");
    return 0;
}

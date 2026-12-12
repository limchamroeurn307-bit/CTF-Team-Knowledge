#include <stdio.h>
#include <string.h>
/* Many small checks on different characters, spread over nested branches: tedious by hand,
   easy for symbolic execution (angr explores the paths and solves the constraints). */
int main(void) {
    char s[64] = {0};
    printf("Flag: ");
    if (!fgets(s, sizeof s, stdin)) return 1;
@CHECKS@
    puts("Correct!");
    return 0;
}

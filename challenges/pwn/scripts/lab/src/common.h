#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void setup(void) { setvbuf(stdin, NULL, _IONBF, 0); setvbuf(stdout, NULL, _IONBF, 0); }

#ifdef WITH_FLAG_FUNCTION   /* only the ret2win-style programs contain a flag printer */
static void print_flag(void) {
    char f[128] = {0};
    FILE *fp = fopen("flag.txt", "r");
    if (!fp) { puts("flag.txt missing"); exit(1); }
    fgets(f, sizeof f, fp);
    printf("%s\n", f);
    fflush(stdout);
}
#endif

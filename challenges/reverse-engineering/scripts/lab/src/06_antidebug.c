#include <stdio.h>
#include <string.h>
#include <sys/ptrace.h>
/* Refuses to work under a debugger (PTRACE_TRACEME fails if already traced).
   Without a debugger, the flag is only decoded into memory and compared with your input. */
static const unsigned char enc[] = { @ENC@ };
int main(void) {
    char in[128], flag[128];
    if (ptrace(PTRACE_TRACEME, 0, 0, 0) == -1) { puts("Debugger detected. Bye."); return 1; }
    for (int i = 0; i < @N@; i++) flag[i] = enc[i] ^ @KEY@;
    flag[@N@] = 0;
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    puts(strcmp(in, flag) == 0 ? "Correct!" : "Nope.");
    memset(flag, 0, sizeof flag);
    return 0;
}

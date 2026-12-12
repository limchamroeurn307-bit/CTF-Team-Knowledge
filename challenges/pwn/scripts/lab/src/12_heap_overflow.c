#include "common.h"
/* Heap overflow: the name buffer (24 bytes) is followed on the heap by a command string that is run with
   system(). read() accepts 128 bytes, so the name can overflow across the next chunk's header. */
int main(void) {
    setup();
    char *name = malloc(24);
    char *cmd = malloc(24);
    strcpy(cmd, "date");
    printf("chunks: name=%p cmd=%p (distance %ld)\n", name, cmd, (long)(cmd - name));
    printf("Your name: ");
    read(0, name, 128);                                                            /* BUG */
    printf("Hi %.24s, running scheduled job '%s'\n", name, cmd);
    system(cmd);
    return 0;
}

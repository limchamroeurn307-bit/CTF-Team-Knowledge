#include "common.h"
/* Executable stack + leaked buffer address: jump to your own shellcode. */
void vuln(void) {
    char buf[128];
    printf("Buffer is at %p\n", (void *)buf);
    printf("Send your payload: ");
    read(0, buf, 256);                 /* 256 > 128 */
}

int main(void) { setup(); vuln(); puts("Bye."); return 0; }

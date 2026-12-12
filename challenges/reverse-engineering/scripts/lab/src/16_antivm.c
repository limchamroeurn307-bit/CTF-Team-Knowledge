#include <stdio.h>
#include <string.h>
/* Anti-VM / anti-analysis: the program refuses to work when it thinks it runs in a VM or sandbox.
   The flag is decoded only after the checks pass. */
static const unsigned char enc[] = { @ENC@ };
static int contains(const char *path, const char *needle) {
    char buf[8192] = {0};
    FILE *f = fopen(path, "r");
    if (!f) return 0;
    size_t n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    return strstr(buf, needle) != NULL;
}
int is_vm(void) {
    if (contains("/proc/cpuinfo", "hypervisor")) return 1;                 /* CPUID hypervisor bit */
    if (contains("/sys/class/dmi/id/product_name", "VirtualBox")) return 1;
    if (contains("/sys/class/dmi/id/sys_vendor", "QEMU")) return 1;
    if (contains("/proc/1/cgroup", "docker")) return 1;
    return 1;   /* this lab sample always treats its host as a sandbox, so the check must be bypassed */
}
int main(void) {
    if (is_vm()) { puts("Analysis environment detected. Exiting."); return 1; }
    char out[sizeof enc + 1] = {0};
    for (size_t i = 0; i < sizeof enc; i++) out[i] = enc[i] ^ 0x3c;
    printf("%s\n", out);
    return 0;
}

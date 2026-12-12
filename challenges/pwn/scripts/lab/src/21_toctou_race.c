#include "common.h"
#include <fcntl.h>
#include <sys/stat.h>
/* TOCTOU race: the file is checked with lstat() (time of check) and opened later (time of use).
   Between the two, the path can be swapped for a symlink to flag.txt. */
int main(int argc, char **argv) {
    struct stat st, fl;
    char data[256] = {0};
    setup();
    if (argc < 2) { puts("usage: ./chall <file>"); return 1; }
    stat("flag.txt", &fl);
    if (lstat(argv[1], &st) != 0 || !S_ISREG(st.st_mode) || st.st_ino == fl.st_ino) {
        puts("denied: only regular files, and not the flag"); return 1;
    }
    puts("checked, opening...");
    usleep(200000);                                                                 /* slow "scan" widens the window */
    int fd = open(argv[1], O_RDONLY);                                               /* BUG: path re-resolved */
    if (fd < 0) { puts("open failed"); return 1; }
    read(fd, data, sizeof data - 1);
    printf("%s", data);
    return 0;
}

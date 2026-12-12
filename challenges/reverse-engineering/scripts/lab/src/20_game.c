#include <stdio.h>
#include <stdint.h>
#include <string.h>
/* Tiny 'game' that loads save.dat. Layout (little-endian): "SAVE" | u16 version | u16 level | u32 gold |
   char name[16] | u32 crc32 of all previous bytes. The shop sells the flag for 1,000,000 gold. */
#pragma pack(push, 1)
struct save { char magic[4]; uint16_t version, level; uint32_t gold; char name[16]; uint32_t crc; };
#pragma pack(pop)
static const unsigned char enc[] = { @ENC@ };
static uint32_t crc32(const unsigned char *p, size_t n) {
    uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < n; i++) { c ^= p[i]; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1))); }
    return ~c;
}
int main(void) {
    struct save s;
    FILE *f = fopen("save.dat", "rb");
    if (!f || fread(&s, sizeof s, 1, f) != 1) { puts("no save.dat"); return 1; }
    fclose(f);
    if (memcmp(s.magic, "SAVE", 4) != 0) { puts("not a save file"); return 1; }
    if (crc32((unsigned char *)&s, sizeof s - 4) != s.crc) { puts("save file corrupted (checksum mismatch)"); return 1; }
    printf("Welcome back %.16s: level %u, %u gold\n", s.name, s.level, s.gold);
    if (s.gold >= 1000000) {
        char out[sizeof enc + 1] = {0};
        for (size_t i = 0; i < sizeof enc; i++) out[i] = enc[i] ^ 0x42;
        printf("Shop: you bought the flag: %s\n", out);
    } else puts("Shop: the flag costs 1000000 gold.");
    return 0;
}

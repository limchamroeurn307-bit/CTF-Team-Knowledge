#include <stdio.h>
#include <string.h>
/* Lab "implant" (benign): it decrypts an embedded RC4 configuration (C2 address, campaign ID) but never
   connects anywhere. Analysts extract such configs statically: find the blob and the key, decrypt offline. */
static const unsigned char config[] = { @CONFIG@ };
static void rc4(const unsigned char *key, size_t kl, unsigned char *d, size_t n) {
    unsigned char S[256]; unsigned i, j = 0, t;
    for (i = 0; i < 256; i++) S[i] = (unsigned char)i;
    for (i = 0; i < 256; i++) { j = (j + S[i] + key[i % kl]) & 255; t = S[i]; S[i] = S[j]; S[j] = (unsigned char)t; }
    i = j = 0;
    for (size_t k = 0; k < n; k++) { i = (i + 1) & 255; j = (j + S[i]) & 255; t = S[i]; S[i] = S[j]; S[j] = (unsigned char)t; d[k] ^= S[(S[i] + S[j]) & 255]; }
}
int main(void) {
    unsigned char key[@KL@];
@KEY@
    unsigned char cfg[sizeof config + 1] = {0};
    memcpy(cfg, config, sizeof config);
    rc4(key, sizeof key, cfg, sizeof config);
    puts("[implant] config loaded; network disabled in this lab build. Exiting.");
    return cfg[0] == '{' ? 0 : 2;
}

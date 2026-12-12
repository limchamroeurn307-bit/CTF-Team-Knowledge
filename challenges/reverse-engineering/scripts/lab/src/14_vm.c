#include <stdio.h>
#include <string.h>
/* Custom bytecode VM. The checker logic is not x86 code: it is data in `code[]`, run by this interpreter.
   Opcodes: 0x01 LOAD i (acc = input[i]) | 0x02 XOR k | 0x03 ADD k | 0x04 ROL n | 0x05 CMP t (fail if acc != t) | 0xFF HALT ok */
static const unsigned char code[] = { @CODE@ };
int main(void) {
    char in[128] = {0};
    printf("Flag: ");
    if (!fgets(in, sizeof in, stdin)) return 1;
    in[strcspn(in, "\n")] = 0;
    if (strlen(in) != @N@) { puts("Nope."); return 0; }
    unsigned char acc = 0;
    for (size_t pc = 0; pc < sizeof code; ) {
        unsigned char op = code[pc++];
        if (op == 0xFF) { puts("Correct!"); return 0; }
        unsigned char arg = code[pc++];
        switch (op) {
            case 0x01: acc = (unsigned char)in[arg]; break;
            case 0x02: acc ^= arg; break;
            case 0x03: acc += arg; break;
            case 0x04: acc = (unsigned char)((acc << arg) | (acc >> (8 - arg))); break;
            case 0x05: if (acc != arg) { puts("Nope."); return 0; } break;
            default: puts("bad opcode"); return 1;
        }
    }
    return 1;
}

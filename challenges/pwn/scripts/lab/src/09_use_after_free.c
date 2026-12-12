#define WITH_FLAG_FUNCTION
#include "common.h"
/* Use-after-free: delete frees the user struct but keeps the pointer; greet still calls through it.
   A note of the same size reuses the freed chunk, so its bytes become the function pointer. */
struct user { void (*greet)(struct user *); char name[24]; };      /* 32 bytes -> 0x30 chunk */
static struct user *u;
static char *note;
static void hello(struct user *x) { printf("Hello, %s!\n", x->name); }
void win(void) { print_flag(); }
int main(void) {
    setup();
    for (;;) {
        int c = 0;
        printf("1) create user  2) delete user  3) write note  4) greet  5) quit\n> ");
        if (scanf("%d%*c", &c) != 1) return 0;
        if (c == 1) { u = malloc(sizeof *u); u->greet = hello; printf("name: "); fgets(u->name, sizeof u->name, stdin); u->name[strcspn(u->name, "\n")] = 0; }
        else if (c == 2 && u) { free(u); puts("deleted"); }           /* BUG: u is not set to NULL */
        else if (c == 3) { note = malloc(32); printf("note: "); read(0, note, 32); }
        else if (c == 4 && u) { u->greet(u); }
        else if (c == 5) return 0;
    }
}

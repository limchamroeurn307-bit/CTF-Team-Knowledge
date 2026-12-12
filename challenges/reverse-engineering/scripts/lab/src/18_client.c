#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
/* Client for a custom binary protocol on 127.0.0.1:62018. Packet: magic 0xC7 | type (1 byte) |
   length (2 bytes, big-endian) | payload XOR 0x5A | checksum (sum of plain payload bytes & 0xFF).
   The client only knows HELLO (1) and STATUS (2); the server has more commands. */
static int send_pkt(int fd, unsigned char type, const char *payload) {
    unsigned char buf[300]; size_t n = strlen(payload); unsigned char sum = 0;
    buf[0] = 0xC7; buf[1] = type; buf[2] = (unsigned char)(n >> 8); buf[3] = (unsigned char)n;
    for (size_t i = 0; i < n; i++) { buf[4 + i] = (unsigned char)payload[i] ^ 0x5A; sum += (unsigned char)payload[i]; }
    buf[4 + n] = sum;
    return (int)write(fd, buf, 5 + n);
}
static void recv_pkt(int fd) {
    unsigned char h[4], body[512];
    if (read(fd, h, 4) != 4) return;
    int n = (h[2] << 8) | h[3];
    int got = 0; while (got < n + 1) { int r = (int)read(fd, body + got, n + 1 - got); if (r <= 0) return; got += r; }
    for (int i = 0; i < n; i++) body[i] ^= 0x5A;
    body[n] = 0;
    printf("server (type %d): %s\n", h[1], body);
}
int main(void) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = { .sin_family = AF_INET, .sin_port = htons(62018) };
    inet_pton(AF_INET, "127.0.0.1", &a.sin_addr);
    if (connect(fd, (struct sockaddr *)&a, sizeof a) != 0) { puts("server not running (python3 run_all.py --serve)"); return 1; }
    send_pkt(fd, 1, "client v1.3"); recv_pkt(fd);
    send_pkt(fd, 2, "uptime"); recv_pkt(fd);
    close(fd);
    return 0;
}

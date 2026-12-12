"""Generators for 28-44 (mathematical and implementation weaknesses)."""
import hashlib
import json
import random
from datetime import datetime, timezone

from Crypto.Cipher import AES
from Crypto.Util.number import getPrime, inverse, bytes_to_long, isPrime
from sympy import nextprime

from gen_classical import write
from gen_modern import aes_cbc
from lablib import rng


def rsa_out(out, fname, **kw):
    write(out, fname, json.dumps(kw, indent=1) + "\n")


def c28(flag, out):
    r = rng("28")
    p = getPrime(512, randfunc=r.randbytes)
    q = int(nextprime(p + r.getrandbits(200)))
    n, e = p * q, 65537
    rsa_out(out, "pub.json", n=n, e=e, c=pow(bytes_to_long(flag.encode()), e, n))
    write(out, "README.txt", "Our key generator picks p, then searches for the next prime after p for q (plus a little noise).\n")


def c29(flag, out):
    r = rng("29")
    shared = getPrime(512, randfunc=r.randbytes)
    ns = [getPrime(512, randfunc=r.randbytes) * getPrime(512, randfunc=r.randbytes) for _ in range(18)]
    victim = shared * getPrime(512, randfunc=r.randbytes)
    other = shared * getPrime(512, randfunc=r.randbytes)
    ns.insert(5, victim)
    ns.insert(13, other)
    e = 65537
    rsa_out(out, "keys.json", e=e, moduli=ns, c=pow(bytes_to_long(flag.encode()), e, victim), encrypted_for_index=5)
    write(out, "README.txt", "20 public keys collected from IoT devices with a weak boot-time RNG. "
          "The flag was encrypted for device #5.\n")


def c30(flag, out):
    r = rng("30")
    n = getPrime(1024, randfunc=r.randbytes) * getPrime(1024, randfunc=r.randbytes)
    rsa_out(out, "pub.json", n=n, e=3, c=pow(bytes_to_long(flag.encode()), 3, n))
    write(out, "README.txt", "2048-bit RSA, e = 3, textbook (no padding). The message is short.\n")


def c31(flag, out):
    r = rng("31")
    n = getPrime(1024, randfunc=r.randbytes) * getPrime(1024, randfunc=r.randbytes)
    m = bytes_to_long(flag.encode())
    rsa_out(out, "two_ciphertexts.json", n=n, e1=17, c1=pow(m, 17, n), e2=65537, c2=pow(m, 65537, n))
    write(out, "README.txt", "The same message was sent to two users who share one modulus.\n")


def c32(flag, out):
    r = rng("32")
    while True:
        p, q = getPrime(512, randfunc=r.randbytes), getPrime(512, randfunc=r.randbytes)
        if q < p < 2 * q:
            break
    n, phi = p * q, (p - 1) * (q - 1)
    while True:
        d = r.getrandbits(240) | 1           # < n^0.25 / 3 (n is ~1024 bits)
        if __import__("math").gcd(d, phi) == 1:
            break
    e = inverse(d, phi)
    rsa_out(out, "pub.json", n=n, e=e, c=pow(bytes_to_long(flag.encode()), e, n))
    write(out, "README.txt", "We picked a small private exponent to make decryption fast on our smart card.\n")


def c33(flag, out):
    r = rng("33")
    m = bytes_to_long(flag.encode())
    keys = []
    for _ in range(3):
        n = getPrime(256, randfunc=r.randbytes) * getPrime(256, randfunc=r.randbytes)
        keys.append({"n": n, "e": 3, "c": pow(m, 3, n)})
    write(out, "broadcast.json", json.dumps(keys, indent=1) + "\n")
    write(out, "README.txt", "The same announcement was sent to three recipients, each with e = 3.\n")


def c34(flag, out):
    r = rng("34")
    while True:                             # p - 1 = 2 * product of 16-bit primes -> B-smooth
        k = 2
        while k.bit_length() < 500:
            k *= getPrime(16, randfunc=r.randbytes)
        if isPrime(k + 1):
            p = k + 1
            break
    q = getPrime(512, randfunc=r.randbytes)
    n, e = p * q, 65537
    rsa_out(out, "pub.json", n=n, e=e, c=pow(bytes_to_long(flag.encode()), e, n))
    write(out, "README.txt", "Our prime generator multiplies many small random primes together and adds 1 until it gets a prime.\n")


def c35(flag, out):
    r = rng("35")
    while True:                             # p - 1 smooth: factors below 2^20
        k, fac = 2, {2}
        while k.bit_length() < 250:
            f = getPrime(20, randfunc=r.randbytes)
            k *= f
            fac.add(f)
        if isPrime(k + 1):
            p = k + 1
            break
    g = 2
    while any(pow(g, (p - 1) // f, p) == 1 for f in fac):   # g = primitive root (order p-1)
        g += 1
    x = r.randrange(2, p - 1)
    key = hashlib.sha256(str(x).encode()).digest()
    write(out, "dlp.json", json.dumps({"p": p, "g": g, "h": pow(g, x, p),
                                       "flag_enc": aes_cbc(key, flag.encode(), r.randbytes(16)).hex()}, indent=1) + "\n")
    write(out, "README.txt", "Find x with g^x = h (mod p). key = SHA-256(str(x)). flag_enc = IV||AES-CBC.\n")


def c36(flag, out):
    ts = int(datetime(2026, 11, 20, 14, 37, 9, tzinfo=timezone.utc).timestamp())
    rr = random.Random(ts)
    key = rr.randbytes(16)
    iv = rr.randbytes(16)
    write(out, "backup.enc", aes_cbc(key, flag.encode(), iv).hex() + "\n")
    write(out, "encrypt_backup.py", "import random, time\nfrom Crypto.Cipher import AES\nfrom Crypto.Util.Padding import pad\n"
          "def encrypt(data):\n    r = random.Random(int(time.time()))\n    key, iv = r.randbytes(16), r.randbytes(16)\n"
          "    return iv + AES.new(key, AES.MODE_CBC, iv).encrypt(pad(data, 16))\n")
    write(out, "README.txt", "Backup file found on the server. Its directory listing says it was created on "
          "2026-11-20 (UTC).\n")


def c37(flag, out):
    r = random.Random(rng("37").getrandbits(64))
    draws = [r.getrandbits(32) for _ in range(624)]
    key = r.getrandbits(128).to_bytes(16, "big")
    write(out, "lottery_draws.txt", "\n".join(map(str, draws)) + "\n")
    write(out, "prize.enc", AES.new(key, AES.MODE_ECB).encrypt(flag.encode().ljust(48, b"\x00")).hex() + "\n")
    write(out, "README.txt", "Our lottery published its last 624 draws (random.getrandbits(32)). The next call,\n"
          "random.getrandbits(128), became the AES-ECB key for the prize file (zero-padded).\n")


def lfsr_stream(state, taps, nbits, L=32):
    out = []
    for _ in range(nbits):
        out.append(state & 1)
        fb = 0
        for t in taps:
            fb ^= (state >> t) & 1
        state = (state >> 1) | (fb << (L - 1))
    return out


def c38(flag, out):
    r = rng("38")
    state, taps = r.getrandbits(32) | 1, [0, 2, 6, 7, 11, 19, 31]
    pt = (b"-----BEGIN FLAG-----\n" + flag.encode() + b"\n-----END FLAG-----\n")
    bits = lfsr_stream(state, taps, len(pt) * 8)
    ks = bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(len(pt)))
    write(out, "flag.pem.enc", bytes(a ^ b for a, b in zip(pt, ks)))
    write(out, "README.txt", "Encrypted with a 32-bit LFSR keystream (bits emitted LSB-first into each byte). "
          "The file is a PEM-style text file.\n")


def c40(flag, out):
    r = rng("40")
    key, nonce = r.randbytes(16), r.randbytes(8)
    lines = ["the backup finished at midnight without any errors",
             "please remember to rotate the database passwords",
             "the new interns start on monday morning at nine",
             "lunch will be provided in the large meeting room",
             "do not forget to lock the server room door tonight",
             "the printer on the second floor is broken again",
             "we moved the weekly meeting to thursday afternoon",
             "the vpn certificate expires at the end of the month",
             "security training is mandatory for every employee",
             "the coffee machine has been repaired by the vendor",
             "our website traffic doubled after the announcement",
             "please submit your expense reports before friday",
             "the fire alarm test is scheduled for wednesday noon",
             "remember that the parking lot will be closed today",
             "the quarterly review slides are in the shared drive",
             "two new laptops arrived and need to be configured",
             "the firewall rules were updated by the network team",
             "customer feedback has been mostly positive this week",
             "the elevator in building b is under maintenance now",
             "we are hiring two more engineers for the cloud team",
             f"flag: {flag}"]
    cts = [AES.new(key, AES.MODE_CTR, nonce=nonce).encrypt(l.encode()).hex() for l in lines]
    write(out, "messages.txt", "\n".join(cts) + "\n")
    write(out, "README.txt", "21 internal messages, all AES-CTR encrypted with the same key and the same nonce.\n")


def c39(flag, out):
    write(out, "README.txt", "nc localhost 6039\n  check <token>  -> 'granted: <flag>' or 'denied'.\n"
          "The token is 8 lowercase hex characters. The server compares it one character at a time.\n")


def c41(flag, out):
    write(out, "README.txt", "nc localhost 6041\nServer prints the flag encrypted with AES-128-CBC (IV||CT, hex).\n"
          "  check <hex IV||CT>  -> 'ok' if the padding is valid, 'bad padding' otherwise.\n")


def c42(flag, out):
    write(out, "README.txt", "nc localhost 6042\nServer prints a message and tag = SHA-256(secret || message) (hex).\n"
          "  verify <hex message> <hex tag>  -> flag if the tag is valid and the message contains b'admin=true'.\n"
          "The secret length is unknown.\n")


def c43(flag, out):
    write(out, "README.txt", "nc localhost 6043\n  submit <hex m1> <hex m2>  -> flag if m1 != m2 and their 'fast hashes' match.\n"
          "fast hash = first 4 bytes of SHA-256.\n")


def c44(flag, out):
    write(out, "README.txt", "nc localhost 6044\n  encrypt <hex>  -> AES-128-ECB(your_input || secret_flag) (hex)\n")


GENERATORS = {f"{n:02d}": globals()[f"c{n:02d}"] for n in range(28, 45)}

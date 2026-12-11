"""Generators for 16-27 (modern primitives). Oracle-based ones (17, 21, 24, 27) only write the
public description; their secrets live in services.py, derived from the same fixed seeds."""
import hashlib
import json

from Crypto.Cipher import AES, ChaCha20, DES
from Crypto.Util.Padding import pad
from Crypto.Util.number import getPrime, inverse, bytes_to_long

from gen_classical import write
from lablib import rng

# secp256k1 (used by 25)
P256K1 = 2**256 - 2**32 - 977
N256K1 = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G256K1 = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
          0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


def ec_add(P, Q, p, a=0):
    if P is None:
        return Q
    if Q is None:
        return P
    if P[0] == Q[0] and (P[1] + Q[1]) % p == 0:
        return None
    if P == Q:
        lam = (3 * P[0] * P[0] + a) * pow(2 * P[1], -1, p) % p
    else:
        lam = (Q[1] - P[1]) * pow(Q[0] - P[0], -1, p) % p
    x = (lam * lam - P[0] - Q[0]) % p
    return (x, (lam * (P[0] - x) - P[1]) % p)


def ec_mul(k, P, p, a=0):
    R = None
    while k:
        if k & 1:
            R = ec_add(R, P, p, a)
        P = ec_add(P, P, p, a)
        k >>= 1
    return R


def aes_cbc(key, pt, iv):
    return iv + AES.new(key, AES.MODE_CBC, iv).encrypt(pad(pt, 16))


def c16(flag, out):
    r = rng("16")
    pin = f"{r.randrange(10000):04d}"
    key = hashlib.sha256(pin.encode()).digest()
    write(out, "flag.enc", aes_cbc(key, flag.encode(), r.randbytes(16)).hex() + "\n")
    write(out, "README.txt", "AES-256-CBC. key = SHA-256(<4-digit PIN>). File = IV || ciphertext (hex).\n")


def c17(flag, out):
    write(out, "README.txt", "nc localhost 6017\n  register <email>  -> hex token = AES-ECB(\"email=<email>&uid=10&role=user\")\n"
          "  login <hex>       -> parses the token; role=admin gets the flag\n"
          "The server strips '&' and '=' from emails.\n")


def des_key(seed: int) -> bytes:
    return hashlib.sha256(seed.to_bytes(2, "big")).digest()[:8]


def c18(flag, out):
    r = rng("18")
    k1, k2 = des_key(r.randrange(65536)), des_key(r.randrange(65536))
    enc = lambda b: DES.new(k2, DES.MODE_ECB).encrypt(DES.new(k1, DES.MODE_ECB).encrypt(b))
    known = b"BEGINMSG"
    write(out, "known_pair.json", json.dumps({"plaintext": known.hex(), "ciphertext": enc(known).hex()}) + "\n")
    write(out, "flag.enc", enc(pad(flag.encode(), 8)).hex() + "\n")
    write(out, "README.txt", "Double DES (2DES, ECB): C = DES_k2(DES_k1(P)). Each key = SHA-256(2-byte seed)[:8].\n"
          "\"Two keys means twice the security,\" says the developer.\n")


def c19(flag, out):
    r = rng("19")
    key, nonce = r.randbytes(32), r.randbytes(12)
    report = json.dumps({"report": "quarterly", "status": "ok", "author": "ops-team",
                         "notes": "All systems nominal. Backups verified. No incidents this quarter."}).encode()
    write(out, "report.json", report)
    write(out, "report.json.enc", ChaCha20.new(key=key, nonce=nonce).encrypt(report))
    write(out, "flag.txt.enc", ChaCha20.new(key=key, nonce=nonce).encrypt(flag.encode()))
    write(out, "README.txt", "Both files were encrypted with ChaCha20 by the same backup job. "
          "The quarterly report was later published (report.json).\n")


def c20(flag, out):
    r = rng("20")
    p, q = getPrime(44, randfunc=r.randbytes), getPrime(44, randfunc=r.randbytes)
    n, e = p * q, 65537
    chunks = [flag.encode()[i:i + 10] for i in range(0, len(flag), 10)]
    cs = [pow(bytes_to_long(c), e, n) for c in chunks]
    write(out, "pubkey_and_ciphertexts.json", json.dumps({"n": n, "e": e, "c": cs}, indent=1) + "\n")
    write(out, "README.txt", "RSA. The flag was split into 10-byte chunks, each encrypted separately.\n")


def c21(flag, out):
    write(out, "README.txt", "nc localhost 6021\nServer sends p, g, B (its DH public key). You send your public key A.\n"
          "Server computes s = A^b mod p, key = SHA-256(str(s)), and sends AES-CBC(flag) as IV||CT hex.\n"
          "It rejects A = 0 and A = 1.\n")


def c22(flag, out):
    r = rng("22")
    p = getPrime(256, randfunc=r.randbytes)
    # cusp y^2 = x^3 (a = b = 0): pick a point by choosing t, x = t^2, y = t^3
    t = r.randrange(2, p)
    P = (t * t % p, t * t * t % p)
    d = r.getrandbits(200)
    Q = ec_mul(d, P, p, 0)
    key = hashlib.sha256(str(d).encode()).digest()
    write(out, "challenge.json", json.dumps({"p": p, "P": P, "Q": Q,
                                             "flag_enc": aes_cbc(key, flag.encode(), r.randbytes(16)).hex()}, indent=1) + "\n")
    write(out, "README.txt", "Elliptic curve y^2 = x^3 + a*x + b over GF(p). We lost a and b, but here are P and Q = d*P.\n"
          "key = SHA-256(str(d)); flag_enc = IV || AES-CBC ciphertext.\n")


WORDS = ["password", "123456", "qwerty", "dragon", "monkey", "letmein", "football", "shadow", "master",
         "sunshine", "princess", "welcome", "freedom", "flower", "cookie", "summer", "winter", "tiger",
         "phoenix", "rainbow", "pepper", "starwars", "batman", "hunter", "silver", "orange", "angkor",
         "mekong", "lotus", "elephant", "coffee", "secret", "matrix", "galaxy", "falcon", "jasmine"]


def c23(flag, out):
    pw = "Mekong2026!"
    write(out, "hash.txt", hashlib.sha256(pw.encode()).hexdigest() + "\n")
    write(out, "wordlist.txt", "\n".join(WORDS) + "\n")
    key = hashlib.sha256(("key:" + pw).encode()).digest()
    write(out, "flag.enc", aes_cbc(key, flag.encode(), rng("23").randbytes(16)).hex() + "\n")
    write(out, "README.txt", "hash.txt = SHA-256(password). Policy: dictionary word, capital first letter, a year, a symbol.\n"
          "flag.enc = IV||AES-CBC, key = SHA-256(\"key:\" + password).\n")


def c24(flag, out):
    write(out, "README.txt", "nc localhost 6024\n  sign <msg>          -> HMAC tag (refuses messages containing 'admin')\n"
          "  verify <msg> <tag>  -> 'role=admin' with a valid tag gets the flag\n"
          "Tags are HMAC-SHA256, hex, truncated 'to save bandwidth'.\n")


def c25(flag, out):
    r = rng("25")
    d = r.randrange(1, N256K1)
    Qpub = ec_mul(d, G256K1, P256K1)
    k = r.randrange(1, N256K1)
    sigs = []
    for msg in (b"transfer 10 to alice", b"transfer 20 to bob"):
        z = int.from_bytes(hashlib.sha256(msg).digest(), "big")
        R = ec_mul(k, G256K1, P256K1)
        rr = R[0] % N256K1
        s = inverse(k, N256K1) * (z + rr * d) % N256K1
        sigs.append({"msg": msg.decode(), "r": rr, "s": s})
    key = hashlib.sha256(str(d).encode()).digest()
    write(out, "signatures.json", json.dumps({"curve": "secp256k1", "pubkey": Qpub, "hash": "sha256",
                                              "signatures": sigs,
                                              "flag_enc": aes_cbc(key, flag.encode(), r.randbytes(16)).hex()},
                                             indent=1) + "\n")
    write(out, "README.txt", "Two ECDSA signatures from our hardware wallet. key = SHA-256(str(private_key)).\n")


def c26(flag, out):
    r = rng("26")
    pw, salt, it = "falcon1999", r.randbytes(8).hex(), 1000
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), it).hex()
    write(out, "hash.txt", f"pbkdf2_sha256${it}${salt}${h}\n")
    write(out, "wordlist.txt", "\n".join(WORDS) + "\n")
    key = hashlib.sha256(pw.encode()).digest()
    write(out, "flag.enc", aes_cbc(key, flag.encode(), r.randbytes(16)).hex() + "\n")
    write(out, "README.txt", "Django-style PBKDF2 hash from a leaked database. Users add a 4-digit year (1950-2026) "
          "to a dictionary word. flag.enc key = SHA-256(password).\n")


def c27(flag, out):
    write(out, "README.txt", "nc localhost 6027\nServer prints n, e and c = flag^e mod n (textbook RSA, no padding).\n"
          "  decrypt <hex c>  -> decrypts anything except the flag ciphertext itself\n")


GENERATORS = {f"{n:02d}": globals()[f"c{n:02d}"] for n in range(16, 28)}
